class STV:
    def __init__(self, s=0.0, c=0.0, n=None, N=None, k=1.0):
        self.k = k # lookahead constant
        if n is not None and N is not None:
            self.n = float(n)
            self.N = float(N)
            self.s = self.n / self.N if self.N > 0 else s
            self.c = self.N / (self.N + self.k)
        else:
            self.s = float(s)
            self.c = float(c)
            if self.c >= 1.0: self.c = 0.999
            self.N = (self.c * self.k) / (1.0 - self.c)
            self.n = self.s * self.N

    def __repr__(self):
        return f"STV(s={self.s:.3f}, c={self.c:.3f})"

class Node:
    def __init__(self, name, base_rate=0.1):
        self.name = name
        self.base_rate = base_rate

    def __repr__(self):
        return f"Node({self.name})"

class Link:
    def __init__(self, link_type, source, target, stv, parents=None):
        self.link_type = link_type 
        self.source = source
        self.target = target
        self.stv = stv
        self.parents = parents if parents else []

    def __repr__(self):
        return f"Link({self.link_type}: {self.source.name} -> {self.target.name}, {self.stv})"
    
class Inference:
    @staticmethod
    def deduce(link1, link2):
        if link1.target != link2.source:
            raise ValueError("Links do not form a chain")
        
        new_s = link1.stv.s * link2.stv.s
        new_c = link1.stv.c * link2.stv.c * link1.stv.s
        
        # We store link1 and link2 as parents
        return Link("Deduction", link1.source, link2.target, STV(s=new_s, c=new_c), parents=[link1, link2])

    @staticmethod
    def revise(link1, link2):
        # Merge raw evidence
        new_n = link1.stv.n + link2.stv.n
        new_N = link1.stv.N + link2.stv.N
        
        # Source and target are usually the same for Revision
        return Link("Revision", link1.source, link1.target, STV(n=new_n, N=new_N), parents=[link1, link2])
    
    @staticmethod
    def abduce(link, target_node):
        p_b_given_a = link.stv.s
        p_a = target_node.base_rate
        p_b = link.target.base_rate
        new_s = (p_b_given_a * p_a) / p_b if p_b > 0 else 0
        new_c = link.stv.c * 0.7 
        return Link("Abduction", link.target, target_node, STV(s=new_s, c=new_c), parents=[link])

class PLNEngine:
    def __init__(self):
        self.knowledge_base = []
        self.patient_facts = {}

    def add_rule(self, link):
        self.knowledge_base.append(link)

    def add_patient_fact(self, node, stv):
        # Wrap the fact in a Link so it can be a parent in the proof tree
        fact_link = Link("Observation", node, node, stv)
        self.patient_facts[node.name] = fact_link

    def forward_chain(self):
        new_conclusions = []
        for fact_name, fact_link in self.patient_facts.items():
            for link in self.knowledge_base:
                if link.source.name == fact_name:
                    res_link = Inference.deduce(fact_link, link)
                    new_conclusions.append(res_link)
        return new_conclusions

    def backward_chain(self, goal_node):
        results = []
        for link in self.knowledge_base:
            if link.target.name == goal_node.name:
                if link.source.name in self.patient_facts:
                    fact_link = self.patient_facts[link.source.name]
                    path = Inference.deduce(fact_link, link)
                    results.append(path)
        return results
    
class ProofTree:
    @staticmethod
    def print_trace(link, depth=0):
        indent = "   " * depth
        connector = "|--" if depth > 0 else "ROOT: "
        
        # Print current link details
        print(f"{indent}{connector}{link.target.name} {link.stv}")
        print(f"{indent}   [Rule: {link.link_type} from {link.source.name}]")
        
        # Recursively print parents
        for parent in link.parents:
            ProofTree.print_trace(parent, depth + 1)

# Execution

# 1. Setup
fever = Node("High Fever", base_rate=0.05)
cough = Node("Persistent Cough", base_rate=0.1)
taste = Node("Loss of Taste", base_rate=0.01)
v_inf = Node("Viral Infection", base_rate=0.02)
covid = Node("COVID-19", base_rate=0.005)

engine = PLNEngine()
engine.add_rule(Link("Rule", fever, v_inf, STV(s=0.8, c=0.9)))
engine.add_rule(Link("Rule", cough, v_inf, STV(s=0.7, c=0.8)))
engine.add_rule(Link("Rule", v_inf, covid, STV(s=0.4, c=0.9)))
engine.add_rule(Link("Rule", taste, covid, STV(s=0.95, c=0.99)))

engine.add_patient_fact(fever, STV(s=1.0, c=1.0))
engine.add_patient_fact(cough, STV(s=1.0, c=1.0))
engine.add_patient_fact(taste, STV(s=1.0, c=1.0))

# 2. Chaining

# Forward: Fever/Cough -> Infection
pathology_links = engine.forward_chain()
v_inf_summary = None
for link in pathology_links:
    if link.target.name == "Viral Infection":
        if v_inf_summary is None:
            v_inf_summary = link
        else:
            # Merging Fever-path and Cough-path via Revision
            v_inf_summary = Inference.revise(v_inf_summary, link)

# Add revised infection fact back to engine
engine.add_patient_fact(v_inf, v_inf_summary.stv)
# Update the provenance: The fact in the engine now points to the revision tree
engine.patient_facts["Viral Infection"] = v_inf_summary 

# Backward: Investigate COVID
covid_conclusions = engine.backward_chain(covid)
final_diagnosis = covid_conclusions[0]
for i in range(1, len(covid_conclusions)):
    final_diagnosis = Inference.revise(final_diagnosis, covid_conclusions[i])

# 4. FINAL OUTPUT
print("PLN PROOF TREE FOR COVID-19 DIAGNOSIS")
ProofTree.print_trace(final_diagnosis)