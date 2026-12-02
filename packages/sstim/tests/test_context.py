#!/usr/bin/env python3
"""Exercise explicit context and supplemental rules against a frozen release.

Synthetic inputs only. A passing fixture demonstrates a structurally valid
description, not that the named imaginary product or framework exists.
"""
from pathlib import Path
import hashlib
import tempfile
import unittest

import sstim

ROOT = Path(__file__).resolve().parents[3]
FROZEN = ROOT / "static/ontology/0.21.0/manifest.json"
IRI = "https://example.org/products/controller"
PREFIX = """@prefix ex: <https://example.org/products/> .
@prefix sstim: <https://w3id.org/sstim#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix sstim-v: <https://w3id.org/sstim/vocab#> .
"""
PRODUCT = PREFIX + """ex:controller a sstim:SensoryStimulationImplementation ;
 rdfs:label "Fixture"@en ;
 dct:description "Synthetic product"@en ;
 sstim:implementsFramework ex:framework .
"""
FRAMEWORK = PREFIX + """ex:framework a sstim:SensoryStimulationFramework ;
 rdfs:label "Synthetic method"@en ;
 dct:description "Synthetic context"@en ;
 sstim:definesTechnique sstim-v:techAmplitudeModulation .
"""


class ContextTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def context(self, text=FRAMEWORK):
        path = self.directory / "context.ttl"
        path.write_text(text, encoding="utf-8")
        return hashlib.sha256(path.read_bytes()).hexdigest() + ":" + str(path)

    def validate(self, text=PRODUCT, **kwargs):
        options = dict(profile="full", version="0.21.0", manifest=FROZEN,
                       offline=True, implementation_iri=IRI)
        if "context" not in kwargs:
            options["context"] = [self.context()]
        options.update(kwargs)
        return sstim.validate(text, **options)

    def test_optional_source_and_website_and_frozen_context(self):
        report = self.validate()
        self.assertTrue(report.ok, str(report))
        self.assertTrue(report.additional_conforms)
        self.assertEqual(report.version, "0.21.0")
        self.assertEqual(report.contexts[0]["sha256"], report.contexts[0]["expected_sha256"])

    def test_untyped_subject_cannot_pass_vacuously(self):
        report = self.validate(PRODUCT.replace("a sstim:SensoryStimulationImplementation ;", ""))
        self.assertFalse(report.additional_conforms)
        self.assertFalse(report.ok)

    def test_missing_label(self):
        self.assertFalse(self.validate(PRODUCT.replace(' rdfs:label "Fixture"@en ;\n', "")).ok)

    def test_unknown_framework(self):
        self.assertFalse(self.validate(PRODUCT.replace("implementsFramework ex:framework", "implementsFramework ex:missing")).ok)

    def test_missing_framework(self):
        report = self.validate(PRODUCT.replace(" ;\n sstim:implementsFramework ex:framework", ""))
        self.assertFalse(report.ok)

    def test_unknown_term(self):
        report = self.validate(context=[self.context(FRAMEWORK.replace("techAmplitudeModulation", "techDoesNotExist"))])
        self.assertTrue(report.undefined)
        self.assertFalse(report.ok)

    def test_context_cannot_mask_candidate(self):
        with self.assertRaisesRegex(sstim.SstimError, "overlaps"):
            self.validate(context=[self.context(FRAMEWORK + '\nex:controller rdfs:label "Mask" .')])

    def test_context_cannot_redefine_vocabulary(self):
        with self.assertRaises(sstim.SstimError):
            self.validate(context=[self.context(FRAMEWORK + '\nsstim:Unknown rdfs:label "invented" .')])

    def test_checksum(self):
        spec = self.context()
        with self.assertRaisesRegex(sstim.SstimError, "checksum"):
            self.validate(context=["0" * 64 + ":" + spec.split(":", 1)[1]])

    def test_wrong_version(self):
        with self.assertRaises(sstim.SstimError):
            self.validate(version="9.9.9")

    def test_duplicate_language_and_untyped_date(self):
        for extra in ('rdfs:label "Other"@en', 'dct:created "2026-12-02"'):
            with self.subTest(extra=extra):
                report = self.validate(PRODUCT + "\nex:controller " + extra + " .")
                self.assertTrue(report.conforms)
                self.assertFalse(report.additional_conforms)
                self.assertFalse(report.ok)

    def test_supplemental_shapes_do_not_replace_normative_gate(self):
        path = self.directory / "extra.ttl"
        path.write_text("""@prefix sh: <http://www.w3.org/ns/shacl#> .
[] a sh:NodeShape ; sh:targetNode <https://example.org/products/controller> .
""", encoding="utf-8")
        report = self.validate(PRODUCT.replace(' rdfs:label "Fixture"@en ;\n', ''),
                               shapes=[path], implementation_iri=None)
        self.assertTrue(report.additional_conforms)
        self.assertFalse(report.conforms)
        self.assertFalse(report.ok)

    def test_external_namespace_rule_not_relaxed_by_context(self):
        canonical = "https://w3id.org/sstim/implementation/example-fixture"
        data = PRODUCT.replace("ex:controller", "<" + canonical + ">")
        self.assertTrue(self.validate(data, implementation_iri=None).minted)
        report = self.validate(data, implementation_iri=canonical)
        self.assertTrue(report.ok, str(report))

    def test_invalid_candidate_identity(self):
        with self.assertRaises(sstim.SstimError):
            self.validate(implementation_iri="https://example.org/products/other")

    def test_cli_json(self):
        import contextlib
        import io
        import json
        from sstim.cli import main
        candidate = self.directory / "candidate.ttl"
        candidate.write_text(PRODUCT, encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["validate", str(candidate), "--profile", "full",
                         "--version", "0.21.0", "--manifest", str(FROZEN),
                         "--offline", "--context", self.context(),
                         "--implementation-iri", IRI, "--json"])
        self.assertEqual(code, 0)
        report = json.loads(output.getvalue())
        self.assertTrue(report["ok"])
        self.assertEqual(report["artifact_sha256"], hashlib.sha256(candidate.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
