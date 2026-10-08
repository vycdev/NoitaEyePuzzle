"""Synthetic-only evaluator semantics controls; no generated trial targets."""
import importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("eval_v5",HERE/"evaluate.py")
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def choice(m):return {"map":m,"joint_score":0.0}
case={"alphabet":"A?B","ciphertext_bodies":[[0,1,2,0],[2,1]]}
truth={"key_label_to_plain_character":["A","?","B"],"plain_bodies":["A?BA","B?"]}
exact=mod.evaluate_selected(case,choice([0,1,2]),truth)
one_wrong=mod.evaluate_selected(case,choice([1,1,2]),truth)
all_wrong=mod.evaluate_selected(case,choice([1,2,0]),truth)
none=mod.evaluate_selected(case,None,truth)
assert exact["selected_map_exact"] and exact["exact_key_entries"]==3 and exact["exact_body_count"]==2 and exact["decoded_text_exact"]
assert not one_wrong["selected_map_exact"] and one_wrong["exact_key_entries"]==2 and not one_wrong["decoded_text_exact"]
assert not all_wrong["selected_map_exact"] and all_wrong["exact_key_entries"]==0 and not all_wrong["decoded_text_exact"]
assert none=={"status":"UNKNOWN_NO_SELECTION"}
print(json.dumps({"status":"PASS","controls":{"exact":[exact["exact_key_entries"],exact["exact_body_count"],exact["decoded_text_exact"]],"one_wrong":[one_wrong["exact_key_entries"],one_wrong["decoded_text_exact"]],"all_wrong":[all_wrong["exact_key_entries"],all_wrong["decoded_text_exact"]],"no_selection":none["status"]}},ensure_ascii=False))
