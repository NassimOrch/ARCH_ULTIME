#!/usr/bin/env python3
"""Calibrate HLCTC thresholds on validation only; never reads test split."""
from __future__ import annotations
import json, sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from arch_ultime.model import ARCHModel

def main():
 torch.set_num_threads(1); cfg=json.loads((ROOT/'configs/arch.json').read_text())
 model=ARCHModel(**cfg['model'])
 state=torch.load(ROOT/'artifacts/checkpoints/latest_arch.pt',map_location='cpu',weights_only=False)
 model.load_state_dict(state['model'],strict=True);model.eval()
 rows=[json.loads(s) for s in (ROOT/'data/validation.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
 confs=[[] for _ in model.core.blocks]; margins=[[] for _ in model.core.blocks]
 with torch.no_grad():
  for row in rows[:80]:
   data=list(row['text'].encode('utf-8'))
   for start in range(0,min(len(data)-1,96*4),96):
    ids=torch.tensor([data[start:start+96]],dtype=torch.long)
    if ids.shape[1]<2: continue
    model(ids)
    for i,block in enumerate(model.core.blocks):
     confs[i].extend(block.attn.diagnostic_confidence.tolist())
     margins[i].extend(block.attn.diagnostic_margin.tolist())
 # Combine blocks and find a conservative pair where no more than 10% validation queries fall back.
 c=torch.tensor([x for group in confs for x in group]); m=torch.tensor([x for group in margins for x in group])
 cands_c=[float(torch.quantile(c,q)) for q in (.01,.02,.03,.05,.075,.10)]
 cands_m=[0.0]+[float(torch.quantile(m,q)) for q in (.001,.005,.01,.02,.03,.05,.075)]
 candidates=[]
 for tc in cands_c:
  for tm in cands_m:
   frac=float(((c<tc)|(m<tm)).float().mean())
   if tm > 0.0 and frac<=0.10: candidates.append((abs(frac-0.05),frac,tc,tm))
 if not candidates: raise RuntimeError('aucun seuil ne respecte le budget de repli 10%')
 _,frac,low,margin=min(candidates)
 high=float(torch.quantile(c,0.90))
 out={'calibration_split':'validation','checkpoint_step':state['step'],'sampled_confidence_count':len(c),'sampled_margin_count':len(m),
      'confidence_quantiles':{str(q):float(torch.quantile(c,q)) for q in (.01,.05,.1,.5,.9,.95,.99)},
      'margin_quantiles':{str(q):float(torch.quantile(m,q)) for q in (.001,.005,.01,.05,.1,.5,.9)},
      'selected_thresholds':{'route_low_threshold':low,'route_high_threshold':high,'ambiguity_margin':margin},
      'measured_union_fallback_fraction_on_calibration_sample':frac,
      'selection_policy':'closest to 5% fallback while not exceeding 10%; choose from empirical validation quantiles',
      'warning':'These are routing thresholds calibrated on a validation subset, not probability calibration.'}
 (ROOT/'reports/router_calibration.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
