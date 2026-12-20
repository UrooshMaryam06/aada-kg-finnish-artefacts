import java.io.File;

import org.semanticweb.HermiT.Reasoner;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLClass;
import org.semanticweb.owlapi.model.OWLDataFactory;
import org.semanticweb.owlapi.model.OWLNamedIndividual;
import org.semanticweb.owlapi.model.OWLOntology;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.profiles.OWLProfileReport;
import org.semanticweb.owlapi.reasoner.InferenceType;
import org.semanticweb.owlapi.reasoner.OWLReasoner;

public final class HermitEvidence {
    private static final String AADA = "https://w3id.org/aada-kg/";

    public static void main(String[] args) throws Exception {
        OWLOntology ontology = OWLManager.createOWLOntologyManager()
                .loadOntologyFromOntologyDocument(new File(args[0]));
        OWLProfileReport profile = new OWL2DLProfile().checkOntology(ontology);
        System.out.println("OWL2DL=" + profile.isInProfile());
        if (!profile.isInProfile()) {
            profile.getViolations().stream().limit(20).forEach(System.out::println);
        }

        OWLReasoner reasoner = new Reasoner.ReasonerFactory().createReasoner(ontology);
        try {
            boolean consistent = reasoner.isConsistent();
            System.out.println("CONSISTENT=" + consistent);
            if (!consistent) {
                return;
            }
            reasoner.precomputeInferences(InferenceType.CLASS_HIERARCHY, InferenceType.CLASS_ASSERTIONS);
            for (OWLClass cls : reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom()) {
                System.out.println("UNSATISFIABLE=" + cls.getIRI());
            }
            for (OWLClass child : ontology.getClassesInSignature()) {
                for (OWLClass parent : reasoner.getSuperClasses(child, true).getFlattened()) {
                    System.out.printf("SubClassOf(<%s> <%s>)%n", child.getIRI(), parent.getIRI());
                }
            }
            for (OWLNamedIndividual individual : ontology.getIndividualsInSignature()) {
                String iri = individual.getIRI().toString();
                if (!iri.startsWith(AADA + "artefact/") && !iri.startsWith(AADA + "fixture/")) {
                    continue;
                }
                for (OWLClass cls : reasoner.getTypes(individual, false).getFlattened()) {
                    System.out.printf("ClassAssertion(<%s> <%s>)%n", cls.getIRI(), iri);
                }
                for (OWLNamedIndividual other : reasoner.getSameIndividuals(individual).getEntities()) {
                    if (!other.equals(individual)) {
                        System.out.printf("SameIndividual(<%s> <%s>)%n", iri, other.getIRI());
                    }
                }
                if (args.length > 1 && args[1].equals("--probe") && iri.startsWith(AADA + "fixture/")) {
                    OWLDataFactory data = ontology.getOWLOntologyManager().getOWLDataFactory();
                    for (String name : new String[] {"PhotographedArtefact", "FoundAtSiteArtefact",
                                                    "IronAgeBronzeArtefact"}) {
                        OWLClass cls = data.getOWLClass(IRI.create(AADA + name));
                        System.out.printf("ComplementCheck(%s %s %s)%n", iri, name,
                            reasoner.isEntailed(data.getOWLClassAssertionAxiom(
                                data.getOWLObjectComplementOf(cls), individual)));
                    }
                }
            }
        } finally {
            reasoner.dispose();
        }
    }
}
