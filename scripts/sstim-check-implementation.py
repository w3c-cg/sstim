#!/usr/bin/env python3
"""Check one proposed implementation identity, independently of canonical instances.

This is a candidate-admission helper, not a new SSTIM profile, certification,
or publication authority. Resolve a frozen Full closure with the existing
Python client. Require explicit hashed context for referenced frameworks and
protocols; no implicit canonical instance merge is permitted.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from pyshacl import validate as shacl_validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS as DCT, RDF, RDFS, XSD
import sstim

S = Namespace("https://w3id.org/sstim#")
SCHEMA = Namespace("https://schema.org/")
PROV = Namespace("http://www.w3.org/ns/prov#")
ROOT = "https://w3id.org/sstim"
TERM = re.compile(r"^https://w3id\.org/sstim(?:/[^/#]+)?#")
VERSION = re.compile(r"\d+\.\d+\.\d+")
HEX = re.compile(r"[0-9a-f]{64}")
MODEL = "sstim-implementation-candidate-check-v1"
ALLOWED = {
    RDF.type, RDFS.label, RDFS.seeAlso, DCT.description, DCT.creator,
    DCT.contributor, DCT.created, DCT.modified, DCT.license, DCT.source,
    DCT.hasPart, DCT.isPartOf, S.implementsFramework, S.implementsProtocol,
    SCHEMA.url, SCHEMA.sameAs, SCHEMA.operatingSystem,
}


def digest(body):
    return hashlib.sha256(body).hexdigest()


def https_iri(value):
    if not isinstance(value, URIRef):
        return False
    url = urlsplit(str(value))
    return url.scheme == "https" and bool(url.hostname) and not url.username and not url.password


def parse(body):
    return Graph().parse(data=body.decode("utf-8"), format="turtle")


def load_release(version, manifest=None, offline=False):
    if not VERSION.fullmatch(version):
        raise ValueError("a frozen x.y.z release is required")
    closure = sstim.resolve_profile("full", version=version, manifest=manifest, offline=offline)
    if closure.is_development or closure.version != version or not closure.shape_modules:
        raise ValueError("resolved profile does not match the requested frozen Full release")
    bodies = closure.read(offline=offline)
    semantic, shapes = Graph(), Graph()
    modules = []
    for module in closure.modules:
        body = bodies[module.id]
        actual = digest(body)
        if actual != module.sha256:
            raise ValueError("module checksum mismatch: " + module.id)
        (shapes if module.is_shapes else semantic).parse(data=body.decode("utf-8"), format="turtle")
        modules.append({"id": module.id, "sha256": actual, "shapes": module.is_shapes})
    return semantic, shapes, modules, closure.version_iri


def check_record(body, product_iri, version, release, dependencies=()):
    """Return a structured result and, only if SHACL ran, its actual RDF report.

    dependencies is a sequence of (source identifier, bytes, expected SHA256).
    A dependency may supply framework/protocol definitions, never statements
    about the candidate root or the released semantic terms. The caller must
    separately establish that its supplied sources and claims are trustworthy.
    """
    semantic, shapes, modules, version_iri = release
    product = URIRef(product_iri)
    graph = parse(body)
    failures = []
    report = {
        "model": MODEL, "product": str(product), "profile": ROOT + "/profile/full",
        "version": version, "versionIri": version_iri, "artifactSha256": digest(body),
        "modules": modules, "dependencies": [], "candidateTriples": len(graph),
        "status": "fail", "shacl": "not-run", "checks": failures,
        "scope": "Implementation identity metadata only; not a product capability, efficacy, safety, publication or certification decision.",
        "validatorVersions": {n: importlib.metadata.version(n) for n in ("pyshacl", "rdflib")},
    }
    def require(condition, message):
        if not condition:
            failures.append(message)

    require(version_iri == ROOT + "/" + version and VERSION.fullmatch(version),
            "requested and resolved release differ")
    require(https_iri(product), "product must be an absolute HTTPS IRI")
    require(not str(product).startswith(ROOT) or
            bool(re.fullmatch(re.escape(ROOT) + r"/implementation/[a-z0-9-]+(?:/[a-z0-9-]+)*", str(product))),
            "SSTIM-owned candidate identities must use the implementation record path, not term space")
    require(set(graph.subjects()) == {product}, "candidate must describe exactly the nominated product subject")
    require((product, RDF.type, S.SensoryStimulationImplementation) in graph,
            "candidate must explicitly declare SensoryStimulationImplementation")
    require(set(graph.predicates()) <= ALLOWED, "unsupported predicate in identity metadata")
    allowed_types = {S.SensoryStimulationImplementation, PROV.SoftwareAgent, SCHEMA.SoftwareApplication, SCHEMA.Product}
    require(set(graph.objects(product, RDF.type)) <= allowed_types,
            "unsupported type in identity metadata")
    for predicate in (RDFS.label, DCT.description):
        values = list(graph.objects(product, predicate))
        require(bool(values) and all(isinstance(v, Literal) and str(v).strip() for v in values),
                f"{predicate} needs nonempty candidate text")
        require(len({v.language or "" for v in values if isinstance(v, Literal)}) == len(values),
                f"{predicate} cannot contain competing values for one language")
    for predicate in (DCT.modified, DCT.created):
        values = list(graph.objects(product, predicate))
        require((len(values) == 1 if predicate == DCT.modified else len(values) <= 1)
                and all(isinstance(v, Literal) and v.datatype == XSD.date and v.ill_typed is not True
                        for v in values), f"{predicate} must be a single valid xsd:date when required/present")
    for predicate in (DCT.source, SCHEMA.url, SCHEMA.sameAs, RDFS.seeAlso):
        values = list(graph.objects(product, predicate))
        require(all(https_iri(v) for v in values), f"{predicate} must use HTTPS IRIs")
        if predicate in (DCT.source, SCHEMA.url):
            require(bool(values), f"{predicate} required on candidate")
        if predicate == SCHEMA.url:
            require(len(values) == 1, "schema:url must identify one primary product website")
    require(all(isinstance(v, Literal) and str(v).strip() for v in graph.objects(product, SCHEMA.operatingSystem)),
            "schema:operatingSystem must use nonempty literal values")
    for predicate in (DCT.creator, DCT.contributor, DCT.license, DCT.hasPart, DCT.isPartOf):
        require(all(isinstance(v, URIRef) for v in graph.objects(product, predicate)),
                f"{predicate} must use IRIs")
    frameworks = set(graph.objects(product, S.implementsFramework))
    protocols = set(graph.objects(product, S.implementsProtocol))
    require(bool(frameworks), "released ImplementationShape requires a framework; do not invent one for general-purpose tools")
    defined = set(semantic.subjects())
    require(product not in defined, "candidate collides with released semantic data")
    context = Graph()
    context_subjects = set()
    for source, dep_body, expected in dependencies:
        actual = digest(dep_body)
        report["dependencies"].append({"source": source, "sha256": actual})
        if not HEX.fullmatch(expected) or actual != expected:
            failures.append("dependency checksum mismatch: " + source)
            continue
        dep = parse(dep_body)
        subjects = {s for s in dep.subjects() if isinstance(s, URIRef)}
        if product in subjects or subjects & defined or subjects & context_subjects:
            failures.append("dependency overlaps candidate or another authoritative graph: " + source)
            continue
        context_subjects |= subjects
        # Parse into the same Graph rather than relying on blank node labels in
        # another document. RDFLib scopes blank nodes per parse.
        context.parse(data=dep_body.decode("utf-8"), format="turtle")
    used = {v for triple in graph + context for v in triple if isinstance(v, URIRef) and TERM.match(str(v))}
    unknown = sorted(str(v) for v in used - defined)
    require(not unknown, "undefined SSTIM terms: " + ", ".join(unknown))
    reference = semantic + context
    for target, cls in [(t, S.SensoryStimulationFramework) for t in frameworks] + [(t, S.SensoryStimulationProtocol) for t in protocols]:
        require(isinstance(target, URIRef) and (target, RDF.type, cls) in reference,
                "unresolved or incorrectly typed framework/protocol reference: " + str(target))
    if failures:
        return report, None
    conforms, rdf_report, _ = shacl_validate(reference + graph, shacl_graph=shapes, advanced=True, debug=False)
    report["shacl"] = "pass" if conforms else "fail"
    report["status"] = "pass" if conforms else "fail"
    if not conforms:
        failures.append("frozen Full SHACL validation failed; inspect RDF report")
    return report, rdf_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--iri", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--manifest", type=Path, help="local frozen manifest; module hashes still checked")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--dependency", action="append", default=[], metavar="SHA256:PATH")
    parser.add_argument("--shacl-report", type=Path, help="write actual RDF report if SHACL ran")
    args = parser.parse_args()
    try:
        deps = []
        for value in args.dependency:
            expected, path = value.split(":", 1)
            p = Path(path)
            deps.append((str(p), p.read_bytes(), expected))
        if args.shacl_report and args.shacl_report.resolve() in {
            args.candidate.resolve(), *(Path(p).resolve() for p, _, _ in deps),
            *([args.manifest.resolve()] if args.manifest else [])
        }:
            raise ValueError("SHACL report must not overwrite an input")
        release = load_release(args.version, args.manifest, args.offline)
        report, rdf_report = check_record(args.candidate.read_bytes(), args.iri, args.version, release, deps)
        if args.shacl_report and rdf_report is not None:
            rdf_report.serialize(destination=args.shacl_report, format="turtle")
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["status"] == "pass" else 1
    except Exception as error:
        print(json.dumps({"model": MODEL, "status": "incomplete", "error": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
