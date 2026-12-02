#!/usr/bin/env python3
"""Synthetic product candidates: test the actual acceptance gate, not a merge
of the product with an already-populated canonical identity."""
from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("implementation_check", ROOT / "scripts/sstim-check-implementation.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)
RELEASE = "0.21.0"
IRI = "https://example.org/products/controller"
PREFIX = """@prefix ex: <https://example.org/products/> .
@prefix sstim: <https://w3id.org/sstim#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix schema: <https://schema.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix sstim-v: <https://w3id.org/sstim/vocab#> .
"""
PRODUCT = PREFIX + """ex:controller a sstim:SensoryStimulationImplementation, schema:SoftwareApplication ;
 rdfs:label "Fictional controller"@en ;
 dct:description "Synthetic software implementation for testing metadata only."@en ;
 dct:modified "2026-12-02"^^xsd:date ;
 dct:source <https://example.org/datasheet> ;
 schema:url <https://example.org/controller> ;
 schema:operatingSystem "Linux" ;
 sstim:implementsFramework ex:framework .
"""
FRAMEWORK = PREFIX + """ex:framework a sstim:SensoryStimulationFramework ;
 rdfs:label "Synthetic method"@en ;
 dct:description "Synthetic test method, not a product claim."@en ;
 sstim:definesTechnique sstim-v:techAmplitudeModulation .
"""
def dependency(body=FRAMEWORK):
    body = body.encode()
    return ("synthetic-framework.ttl", body, check.digest(body))

class CandidateCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release = check.load_release(RELEASE, ROOT / "static/ontology" / RELEASE / "manifest.json", True)

    def evaluate(self, text=PRODUCT, deps=None, version=RELEASE, iri=IRI):
        return check.check_record(text.encode(), iri, version, self.release,
                                  [dependency()] if deps is None else deps)

    def reject(self, text, message, **kwargs):
        result, rdf = self.evaluate(text, **kwargs)
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["shacl"], "not-run")
        self.assertIsNone(rdf)
        self.assertTrue(any(message in problem for problem in result["checks"]), result)

    def test_positive_frozen_profile(self):
        result, rdf = self.evaluate()
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual(result["shacl"], "pass")
        self.assertIsNotNone(rdf)
        self.assertEqual(result["versionIri"], "https://w3id.org/sstim/" + RELEASE)
        self.assertEqual(result["artifactSha256"], check.digest(PRODUCT.encode()))

    def test_missing_label(self):
        self.reject(PRODUCT.replace(' rdfs:label "Fictional controller"@en ;\n', ''), "needs nonempty candidate text")

    def test_missing_type(self):
        self.reject(PRODUCT.replace("sstim:SensoryStimulationImplementation, ", ""), "explicitly declare")

    def test_missing_framework(self):
        self.reject(PRODUCT.replace(" ;\n sstim:implementsFramework ex:framework", ""), "requires a framework")

    def test_unresolved_framework(self):
        self.reject(PRODUCT.replace("implementsFramework ex:framework", "implementsFramework ex:nonexistent"), "unresolved")

    def test_unknown_term(self):
        self.reject(PRODUCT, "undefined SSTIM terms", deps=[dependency(FRAMEWORK.replace("techAmplitudeModulation", "techDoesNotExist"))])

    def test_wrong_version(self):
        self.reject(PRODUCT, "release differ", version="9.9.9")

    def test_dependency_overlay(self):
        self.reject(PRODUCT, "overlaps candidate", deps=[dependency(FRAMEWORK + '\nex:controller rdfs:label "Mask" .')])

    def test_checksum(self):
        self.reject(PRODUCT, "checksum mismatch", deps=[("wrong", FRAMEWORK.encode(), "0"*64)])

    def test_unknown_predicate(self):
        self.reject(PRODUCT + '\nex:controller ex:reportedTechnique sstim-v:techAmplitudeModulation .', "unsupported predicate")

    def test_competing_description(self):
        self.reject(PRODUCT + '\nex:controller dct:description "Competing"@en .', "competing values")

    def test_untyped_date(self):
        self.reject(PRODUCT.replace("^^xsd:date", ""), "valid xsd:date")

    def test_missing_source(self):
        self.reject(PRODUCT.replace(" dct:source <https://example.org/datasheet> ;\n", ""), "required on candidate")

    def test_no_term_minting(self):
        self.reject(PRODUCT, "implementation record path", iri="https://w3id.org/sstim#FakeProduct")

    def test_shape_failure_not_masked(self):
        # The context itself must conform: a typed framework without its
        # required definesTechnique property cannot validate.
        bad = FRAMEWORK.replace(' ;\n sstim:definesTechnique sstim-v:techAmplitudeModulation', '')
        result, rdf = self.evaluate(deps=[dependency(bad)])
        self.assertEqual(result["status"], "fail", result)
        self.assertEqual(result["shacl"], "fail")
        self.assertIsNotNone(rdf)

if __name__ == "__main__":
    unittest.main()
