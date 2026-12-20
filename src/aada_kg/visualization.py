import json
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from rdflib import RDF, RDFS

from .common import ROOT, PROCESSED
from .conversion import RDF_OUTPUT, SAMPLES
from .ontology import AADA, OBJECT_PROPERTIES, SUBCLASSES, graph
from .reasoning import DEFINED, EVIDENCE

OUTPUT = ROOT / "outputs/visualizations"
PALETTE = ["#28615c", "#b36430", "#455d87"]


def save(fig, name):
    fig.savefig(OUTPUT / f"{name}.png", dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def diagram(edges, name, title, layout=None):
    network = nx.DiGraph()
    for subject, predicate, obj in edges:
        network.add_edge(subject, obj, label=predicate)
    if not network:
        return
    pos = layout if layout is not None else nx.spring_layout(network, seed=42, k=1.8, iterations=200)
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_title(title, loc="left", fontsize=18, fontweight="bold", pad=16)
    nx.draw_networkx_edges(network, pos, ax=ax, arrows=True, arrowstyle="-|>", arrowsize=20,
                           node_size=1800, width=1.2, edge_color="#6c7a86")
    nx.draw_networkx_edge_labels(network, pos, ax=ax, font_size=8, rotate=False,
                                edge_labels=nx.get_edge_attributes(network, "label"))
    for node, (x, y) in pos.items():
        ax.text(x, y, "\n".join(textwrap.wrap(node, 23)), va="center", ha="center", fontsize=9,
                bbox={"boxstyle": "round,pad=0.55", "facecolor": "#e5efec", "edgecolor": PALETTE[0]})
    ax.margins(0.2)
    ax.axis("off")
    save(fig, name)


def bar(values, name, title, xlabel="Catalogue rows"):
    fig, ax = plt.subplots(figsize=(9, max(3, len(values) * 0.55)))
    values.plot.barh(ax=ax, color=PALETTE[0], edgecolor="white")
    ax.bar_label(ax.containers[0], padding=4, fmt="%d")
    ax.margins(x=0.16)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("")
    ax.spines[["top", "right", "left"]].set_visible(False)
    save(fig, name)


def curated_figures(asserted):
    def node_label(node):
        photo_id = asserted.value(node, AADA.photoId)
        if photo_id is not None:
            return f"Photo {photo_id}"
        return str(asserted.value(node, RDFS.label) or asserted.value(node, AADA.collectionNumber)
                   or asserted.value(node, AADA.siteName) or str(node).rsplit("/", 1)[-1])

    focus = AADA["artefact/KM_20648_2"]
    sample = [(node_label(focus), "rdf:type" if p == RDF.type else str(p).rsplit("/", 1)[-1], node_label(obj))
              for p, obj in asserted.predicate_objects(focus)
              if p in {AADA.foundAt, AADA.heldBy, AADA.hasPhoto, AADA.hasPhase,
                       AADA.identifiedAs, AADA.hasMaterial, RDF.type}]
    diagram(sample, "03_sample_abox", "KM 20648:2 and its asserted relationships")
    sites = []
    layout = {}
    examples = (AADA["artefact/KM_20648_2"], AADA["artefact/KM_14532"], AADA["artefact/KM_21967_1"])
    for row, artefact in enumerate(examples):
        site = asserted.value(artefact, AADA.foundAt)
        municipality = asserted.value(site, AADA.locatedInMunicipality)
        labels = [node_label(node) for node in (artefact, site, municipality)]
        sites.extend([(labels[0], "foundAt", labels[1]), (labels[1], "locatedInMunicipality", labels[2])])
        for column, label in enumerate(labels):
            layout[label] = (column * 2.5, -row)
    diagram(sites, "04_find_locations", "Artefacts, sites and municipalities", layout)
    holdings = pd.Series([node_label(museum) for _, museum in asserted.subject_objects(AADA.heldBy)])
    bar(holdings.value_counts().sort_values(), "05_museum_holdings",
        "Museums represented in the curated sample", xlabel="Sample artefacts with a holding museum")
    return node_label


def visualize(curated_only=False):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    asserted = graph().parse(SAMPLES / "manual_sample.ttl")
    node_label = curated_figures(asserted)
    if curated_only:
        return
    domain = [(domain, prop, target) for prop, (domain, target, _) in OBJECT_PROPERTIES.items()]
    diagram(domain, "01_tbox", "AADA object-property model", {
        "Artefact": (0, 0), "ArchaeologicalSite": (-2.45, 0), "Municipality": (-5.25, 0),
        "Collection": (-2.4, 1.65), "SubPeriod": (-0.95, 2.25), "Period": (1.5, 1.85),
        "Material": (2.25, 0.15), "Photograph": (1.25, -1.7),
        "TypeIdentification": (-0.65, -2.0), "Museum": (-2.25, -1.35),
    })
    hierarchy = [(name, "subclass", "Artefact") for name in SUBCLASSES]
    diagram(hierarchy, "02_class_hierarchy", "Asserted artefact class hierarchy")
    links = graph().parse(RDF_OUTPUT / "aada_external_links.ttl")
    external = [(node_label(s), str(p).split("#")[-1],
                 f"{'Wikidata' if 'wikidata' in str(o) else 'DBpedia'} {o.rsplit('/', 1)[-1]}")
                for s, p, o in sorted(links) if s in {
                    AADA["material/Bronze"], AADA["museum/KM"], AADA["municipality/Turku"]}]
    diagram(external, "06_external_links", "Reviewed external links from selected entities")
    types = EVIDENCE / "hermit_sample_memberships.ttl"
    if types.exists():
        classified = graph().parse(types)
        fig, ax = plt.subplots(figsize=(9, 4.5))
        indices = list(range(len(DEFINED)))
        counts = [len(set(classified.subjects(RDF.type, AADA[cls]))) for cls in DEFINED]
        ax.barh(indices, counts, color=PALETTE[2], label="HermiT inferred")
        ax.scatter([len(set(asserted.subjects(RDF.type, AADA[cls]))) for cls in DEFINED],
                   indices, color=PALETTE[1], label="Asserted", zorder=3)
        ax.set_yticks(indices, DEFINED)
        ax.set_xlabel("Sample members")
        ax.set_title("Defined-class membership in the sample", loc="left", fontweight="bold")
        ax.legend()
        save(fig, "07_asserted_inferred")
    records = pd.read_csv(PROCESSED / "normalized.csv", dtype=str)
    bar(records.period.value_counts().sort_values(), "08_period_distribution", "Selected rows by period")
    bar(records["class"].value_counts().sort_values(), "09_category_distribution", "Selected rows by artefact class")
    coverage = pd.DataFrame(json.loads((ROOT / "data/external/coverage.json").read_text(encoding="utf-8"))).T
    fig, ax = plt.subplots(figsize=(9, 4.5))
    rates = coverage[["linked", "unlinked"]].div(coverage["entities"], axis=0) * 100
    rates.plot.barh(stacked=True, ax=ax, color=[PALETTE[0], "#c6cccf"])
    for row, (_, coverage_row) in enumerate(coverage.iterrows()):
        ax.text(102, row, f"{coverage_row.linked}/{coverage_row.entities}", va="center")
    ax.set_xlim(0, 117)
    ax.set_xlabel("Share of local entities (%)")
    ax.set_title("Verified external identity and material coverage", loc="left", fontweight="bold")
    save(fig, "10_linking_coverage")
    print("Figures written to", OUTPUT)
