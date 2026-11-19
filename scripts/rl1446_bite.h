 // Follow the ordinary OFF decisions on one planted path. The alternate arm
 // at each split is exactly the sibling that the solver would try.
 struct BiteResult {
  bool available = false;
  bool rejected = false;
  int first_window = -1;
 };

 BiteResult bite_check(DeckRelations& arm, const Partial& p, int depth) {
  size_t mark = trail.size();
  auto initial = arm.check(*this, p.text, false);
  auto current = p;
  while (!current.bad) {
   bool changed;
   if (!arm.filter(*this, current.text, depth, changed)) { current.bad = true; break; }
   if (!changed) break;
   current = partial();
  }
  undo(mark);
  return {initial.applied > 0, current.bad, initial.first_window};
 }

 void measure_bite() {
  if (!tracker || relations.windows.empty() || shuffled_relations.windows.empty())
   throw runtime_error("bite walk needs a planted tracker and both deck tables");
  ofstream receipt(out + ".bite.jsonl");
  auto emit = [&](const BiteResult& result) {
   receipt << "{\"applies\":" << (result.available ? "true" : "false")
           << ",\"rejects\":" << (result.rejected ? "true" : "false")
           << ",\"first_window\":" << result.first_window << "}";
  };
  Partial planted = partial();
  for (int depth = 0; ; ++depth) {
   if (elapsed() >= cap) throw Stop();
   if (planted.bad || !truthcompatible()) throw runtime_error("planted OFF walk diverged");
   receipt << "{\"depth\":" << depth << ",\"planted_rel\":";
   emit(bite_check(relations, planted, depth));
   receipt << ",\"planted_shuffled\":";
   emit(bite_check(shuffled_relations, planted, depth));

   int v = prefix_choice();
   if (v < 0) v = planted.need;
   if (v < 0) { receipt << ",\"end\":true}\n"; break; }
   int p = v/(2*n), r = v%n;
   bool inverse = v%(2*n) >= n;
   Mask opts = d[v];
   int y = bit(opts), baseline = inverse ? (r+n-1)%n : (r+1)%n;
   if (p < a && support < n && (opts & (Mask(1) << baseline))) y = baseline;
   Mask single = Mask(1) << y;
   bool first_is_truth = y == truthvals[v];
   Mask sibling = first_is_truth ? full & ~single : single;
   Mask next_truth = first_is_truth ? single : full & ~single;

   const size_t mark = trail.size();
   bool base_legal = reduce(v, sibling) && propagate();
   if (!base_legal && p < a) activity[p] += 1.0;
   receipt << ",\"sibling_depth\":" << depth+1
           << ",\"base_propagation\":" << (base_legal ? "true" : "false");
   if (base_legal) {
    auto other = partial();
    receipt << ",\"base_suffix\":" << (!other.bad ? "true" : "false");
    if (!other.bad) {
     receipt << ",\"sibling_rel\":";
     emit(bite_check(relations, other, depth+1));
     receipt << ",\"sibling_shuffled\":";
     emit(bite_check(shuffled_relations, other, depth+1));
    }
   }
   receipt << "}\n";
   undo(mark);
   if (!reduce(v, next_truth) || !propagate())
    throw runtime_error("planted branch failed ordinary propagation");
   planted = partial();
   trail.clear();
  }
  status = "BITE_COMPLETE";
 }
