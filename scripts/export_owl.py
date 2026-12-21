#!/usr/bin/env python3
"""Export a snapshot to OWL so that a reasoner (via ROBOT) can check it.

Export choices (they decide what the reasoner can find; see docs/owl-export.md):
  - every entity with "subclass of" (P279), or used as the object of P279 or of
    "instance of" (P31), is an owl:Class;
  - P279 -> rdfs:subClassOf;
  - each non-deprecated "disjoint union of" (P2738) -> owl:AllDisjointClasses
    over its list items. Only disjointness is exported, not the covering
    ("every instance is in one of them"), which open-world OWL could not check;
  - P31 whose subject is itself a class (metaclass statements, class order)
    is NOT exported: OWL 2 DL cannot reason over it. Those checks stay in SPARQL;
  - P31 of individuals -> rdf:type, only with --abox (off by default, so that
    unsatisfiable classes are reported instead of an inconsistent ontology);
  - English and Italian labels are kept.

Usage:
  python scripts/export_owl.py --snapshot build/snapshot/asis.ttl --out build/owl/asis.owl
"""
import argparse
from pathlib import Path

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS
from rdflib.collection import Collection
from rdflib import BNode

WDT = Namespace("http://www.wikidata.org/prop/direct/")
P = Namespace("http://www.wikidata.org/prop/")
PQ = Namespace("http://www.wikidata.org/prop/qualifier/")
WIKIBASE = Namespace("http://wikiba.se/ontology#")
ONTOLOGY_IRI = URIRef("https://github.com/gbergamin/sa-test-cycle/snapshot.owl")


def export(snapshot, abox=False):
    g = Graph()
    g.parse(snapshot, format="turtle")
    o = Graph()
    o.bind("owl", OWL)
    o.bind("wd", "http://www.wikidata.org/entity/")
    o.add((ONTOLOGY_IRI, RDF.type, OWL.Ontology))

    classes = set()
    for s, _, sup in g.triples((None, WDT.P279, None)):
        classes.update([s, sup])
        o.add((s, RDFS.subClassOf, sup))
    classes.update(t for _, _, t in g.triples((None, WDT.P31, None)))
    unions = 0
    for _, _, st in g.triples((None, P.P2738, None)):
        if (st, WIKIBASE.rank, WIKIBASE.DeprecatedRank) in g:
            continue
        members = sorted(set(g.objects(st, PQ.P11260)))
        if len(members) < 2:
            continue
        classes.update(members)
        node = BNode()
        o.add((node, RDF.type, OWL.AllDisjointClasses))
        lst = BNode()
        Collection(o, lst, members)
        o.add((node, OWL.members, lst))
        unions += 1
    individuals = 0
    if abox:
        for s, _, t in g.triples((None, WDT.P31, None)):
            if s not in classes:
                o.add((s, RDF.type, OWL.NamedIndividual))
                o.add((s, RDF.type, t))
                individuals += 1
    for c in classes:
        o.add((c, RDF.type, OWL.Class))
        for label in g.objects(c, RDFS.label):
            o.add((c, RDFS.label, label))
    return o, len(classes), unions, individuals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--abox", action="store_true", help="also export instance-of of individuals")
    args = ap.parse_args()
    o, n_classes, n_unions, n_ind = export(args.snapshot, args.abox)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    o.serialize(args.out, format="xml")
    print(f"{args.out}: {n_classes} classes, {n_unions} disjointness axioms, {n_ind} individuals")


if __name__ == "__main__":
    main()
