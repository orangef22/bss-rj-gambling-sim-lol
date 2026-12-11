import random
import math
import ast
import operator
import itertools

BEES = {
    "common":[
        "basic"
    ],
    "rare":[
        "bomber",
        "brave",
        "bumble",
        "cool",
        "hasty",
        "looker",
        "rad",
        "rascal",
        "stubborn"
    ],
    "epic":[
        "bubble",
        "bucko",
        "commander",
        "demo",
        "exhausted",
        "fire",
        "frosty",
        "honey",
        "rage",
        "riley",
        "shocked"
    ],
    "legendary":[
        "baby",
        "carpenter",
        "demon",
        "diamond",
        "lion",
        "music",
        "ninja",
        "shy"
    ],
    "mythic":[
        "buoyant",
        "fuzzy",
        "precise",
        "spicy",
        "tadpole",
        "vector"
    ],
    "event":[
        "bear",
        "cobalt",
        "crimson",
        "digital",
        "festive",
        "gummy",
        "photon",
        "puppy",
        "tabby",
        "vicious",
        "windy"
    ],
}

rarity_dist = {
    "rar":0.69996, # approx
    "epc":0.27,
    "leg":0.03,
    "myt":0.00004
}
gifted_dist = {
    "gif":0.004,
    "n_gif":0.996
}
mutated_dist = {
    "mut":0.0002,
    "n_mut":0.9998
}
varlist = {
    "rarity":rarity_dist,
    "gifted":gifted_dist,
    "mutated":mutated_dist
}

kw_map = {
    "rar":"rare",
    "epc":"epic",
    "leg":"legendary",
    "myt":"mythic"
}

class logic_to_prob_condenser:
    def __init__(self, varlist: dict[str, dict[str, float]]):
        self.varlist = varlist
        self.event_to_var = {}

        for var_name, dist in varlist.items():
            if not math.isclose(sum(dist.values()), 1.0, rel_tol=1e-6):
                raise ValueError(
                    f"Distribution for '{var_name}' must sum to 1.0."
                )
            for event in dist:
                if event in self.event_to_var:
                    raise ValueError(
                        f"Duplicate event name '{event}' across variables."
                    )
                self.event_to_var[event] = var_name

        var_names = list(varlist.keys())
        value_lists = [list(varlist[v].items()) for v in var_names]

        self._sample_space = []
        for outcome in itertools.product(*value_lists):
            active_events = {event for event, _ in outcome}
            prob = math.prod(p for _, p in outcome)
            self._sample_space.append((active_events, prob))

    def _preprocess(self, expr: str) -> str:
        tokens = (
            expr.replace("(", " ( ")
            .replace(")", " ) ")
            .split()
        )
        mapped = []
        for tok in tokens:
            low = tok.lower()
            if low in ("and", "or", "not"):
                mapped.append(low)
            elif low == "xor":
                mapped.append("^")
            else:
                mapped.append(tok)
        return " ".join(mapped)

    def _eval_ast(self, node: ast.AST, active_events: set[str]) -> bool:
        """Safely evaluate a parsed boolean AST against a single elementary outcome."""
        if isinstance(node, ast.Expression):
            return self._eval_ast(node.body, active_events)

        if isinstance(node, ast.Name):
            if node.id not in self.event_to_var:
                raise ValueError(f"Unknown event identifier: '{node.id}'")
            return node.id in active_events

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not self._eval_ast(node.operand, active_events)

        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                return all(self._eval_ast(v, active_events) for v in node.values)
            if isinstance(node.op, ast.Or):
                return any(self._eval_ast(v, active_events) for v in node.values)

        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitXor):
            left = self._eval_ast(node.left, active_events)
            right = self._eval_ast(node.right, active_events)
            return operator.xor(left, right)

        raise ValueError(f"Unsupported syntax in expression: {ast.dump(node)}")

    def evaluate(self, inp_string:str=None):
        normalized = self._preprocess(inp_string)
        try:
            tree = ast.parse(normalized, mode="eval")
        except SyntaxError as e:
            raise ValueError(f"Invalid logic expression: '{inp_string}'") from e

        total_prob = sum(
            prob
            for active_events, prob in self._sample_space
            if self._eval_ast(tree, active_events)
        )

        active_list = [
            (active_events, prob/total_prob)
            for active_events, prob in self._sample_space
            if self._eval_ast(tree, active_events)
        ]
        
        return total_prob, active_list

    def reset(self):
        return 1,self._sample_space

def listreplace(str,toreplace):
    for i in toreplace:
        for j in range(len(i)-1):
            str = str.replace(i[j+1],i[0])
    return str

def rdist_tuplelist(tl):
    randvar = random.random()
    x = 0
    for samp,p in tl:
        x += p
        if x > randvar:
            return samp

def uniform_binary_dotill_dist(p):
    if p == 0:
        return "inf"
    elif p == 1:
        return 1
    elif 0 < p < 1:
        x = random.random()
        return math.ceil((math.log(1-x))/(math.log(1-p)))
    else: return "range_error"


radioactive = False
l_condenser = logic_to_prob_condenser(varlist)
p_out, aclist = l_condenser.reset()

inp = input("> ")
while inp != "end":
    if inp in ["auto","autojelly","settings"]:
        p_out = 0
        while p_out == 0:
            logicinp = input("> logic > ")
            if logicinp == "reset":
                p_out, aclist = l_condenser.reset()
            else:
                logicinp = listreplace(logicinp,[
                    ["gif","gifted"],
                    ["mut","mutated"],
                    ["rar","rare"],
                    ["epc","epic"],
                    ["leg","legendary"],
                    ["myt","mythic"]
                ])
                try:
                    p_out, aclist = l_condenser.evaluate(logicinp)
                except ValueError:
                    print("^^invalid syntax^^")
                else:
                    if p_out == 0:
                        print("failed: impossible event")
                    else:
                        print("success!")
                        print(f"p: {p_out}")

    elif inp in ["","j","jelly","rj","rjelly"]:
        b_cfg = rdist_tuplelist(aclist)
        bee = ""
        if "mut" in b_cfg:
            bee = bee + "mutated "
        if "gif" in b_cfg:
            bee = bee + "gifted "
        for kw in kw_map:
            if kw in b_cfg:
                rarity = kw_map[kw]
                bee = bee + random.choice(BEES[rarity])
        bee = f"{bee} bee ({rarity})"
        print(bee)
        j_count = uniform_binary_dotill_dist(p_out)
        print(f"rj: {j_count}")
    
    print()
    inp = input("> ")