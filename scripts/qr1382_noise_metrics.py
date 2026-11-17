"""Identical statistics for original QR noise and matched synthetic images."""
from qr1382_common import *
import numpy as np
import re,zxingcpp
W=468;N=3*W

def latent_residual(noise,offset):
    """Same censored-bank envelope estimator on original and each synthetic image."""
    r=np.concatenate([noise[:,:,k] for k in range(3)]).astype(float)
    coords=offset[:,None]+np.arange(W)[None,:];length=int(coords.max())+1
    visible=(r!=0)&(np.abs(r)<255)
    cnt=np.bincount(coords[visible],minlength=length)
    plus=np.bincount(coords[visible],weights=(r[visible]>0).astype(float),minlength=length)
    sign=np.where(plus>=cnt/2,1,-1)
    mag=np.full(length,10000.);np.minimum.at(mag,coords[visible],np.abs(r[visible]))
    latent=mag*sign;latent[cnt==0]=np.nan
    valid=visible&(cnt[coords]>=30)&(np.abs(latent[coords])>=10)&(np.sign(r)==sign[coords])
    residual=np.abs(r)-mag[coords];residual[~valid]=np.nan
    return residual.reshape(3,W,W).transpose(1,2,0),latent,cnt

def copies(noise,offset):
    rows=np.concatenate([noise[:,:,k] for k in range(3)])
    ds=[];pos=[];counts=[];visible_counts=[];row_sums=[]
    for i in range(1,N):
        j=int(np.argmin(abs(offset[:i]-offset[i])));shift=int(offset[j]-offset[i])
        lo=max(0,-shift);hi=min(W,W-shift)
        if hi-lo<120:continue
        x=np.arange(lo,hi);a=rows[i,x+shift];b=rows[j,x]
        ok=(a!=0)&(b!=0)&(np.abs(a)<255)&(np.abs(b)<255)&(np.sign(a)==np.sign(b))
        delta=(a-b)[ok].astype(int);xs=(x+shift)[ok]
        ds.extend(delta.tolist());pos.extend(xs[delta!=0].tolist())
        counts.append(np.count_nonzero(delta));visible_counts.append(len(delta));row_sums.append(float(delta.sum()))
    return np.array(ds,dtype=np.int16),np.array(pos,dtype=np.int16),np.array(counts),np.array(visible_counts),np.array(row_sums)

def entropy(values,bins):
    a=np.bincount(values,minlength=bins);p=a[a>0]/len(values)
    return float(-np.sum(p*np.log2(p)))

def max_printable(data):
    best=max(re.finditer(rb'[\x20-\x7e]+',data),key=lambda m:m.end()-m.start(),default=None)
    return (best.end()-best.start(),best.group().decode()) if best else (0,'')

def streams(delta,pos):
    """Literal byte readings only; no letter fitting or Eye data is accessed."""
    out={'signed_delta_mod256':(delta%256).astype(np.uint8).tobytes(),
         'absolute_delta':abs(delta).astype(np.uint8).tobytes(),
         'difference_positions_mod256':(pos%256).astype(np.uint8).tobytes()}
    for name,bits in [('nonzero',delta!=0),('negative',delta<0),('positive',delta>0)]:
        for phase in range(8):
            out[f'{name}_bits_phase{phase}']=np.packbits(bits[phase:]).tobytes()
    trits=np.sign(delta).astype(np.int16)+1
    for phase in range(5):
        t=trits[phase:];t=t[:len(t)//5*5].reshape(-1,5)
        for rev in (False,True):
            by=(t*(3**np.arange(5) if rev else 3**np.arange(4,-1,-1))).sum(1).astype(np.uint8)
            out[f'5trit_phase{phase}_reverse{rev}']=by.tobytes()
    return out

def phase_spread(values,modulus):
    groups=np.bincount(values%modulus,minlength=modulus)
    return float(((groups-groups.mean())**2).sum()/max(groups.mean(),1))

def features(noise,offset,residual):
    d,pos,c,v,sums=copies(noise,offset);present=v>0;rates=c[present]/v[present]
    st=streams(d,pos);runs={k:max_printable(b)[0] for k,b in st.items()}
    vals=residual[np.isfinite(residual)].astype(int)
    f={'copy_nonzero_fraction':float(np.mean(d!=0)),'copy_row_rate_sd':float(rates.std()),
       'copy_delta_mean':float(d.mean()),'copy_delta_variance':float(d.var()),
       'copy_row_sum_lag1':float(np.corrcoef(sums[:-1],sums[1:])[0,1]),
       'byte_printable_max_over_37_views':max(runs.values()),
       'fine_entropy':entropy(vals,10),'fine_zero_fraction':float(np.mean(vals==0)),
       'fine_maximum':int(vals.max()),'offset_distinct':len(set(offset.tolist()))}
    # Phase counts, QR module footprints, 83 and five-position groupings.
    for modulus in (5,8,12,33,83):f[f'difference_position_phase_chisq_{modulus}']=phase_spread(pos,modulus)
    for c0,c1 in ((0,1),(0,2),(1,2)):
        a=residual[:,:,c0];b=residual[:,:,c1];m=np.isfinite(a)&np.isfinite(b)
        f[f'fine_RGB_correlation_{c0}{c1}']=float(np.corrcoef(a[m],b[m])[0,1])
    for axis in (0,1):
        av=np.nanmean(residual,axis=tuple(j for j in range(3) if j!=axis))
        f[f'fine_axis_mean_sd_{axis}']=float(np.std(av))
        f[f'fine_axis_lag1_{axis}']=float(np.corrcoef(av[:-1],av[1:])[0,1])
    # 7-bit groups as a literal 83-symbol carrier: acceptance and entropy.
    bits=(d!=0).astype(np.uint8);g=bits[:len(bits)//7*7].reshape(-1,7)
    symbols=(g*(2**np.arange(6,-1,-1))).sum(1);ok=symbols<83
    f['seven_bit_83_acceptance']=float(ok.mean());f['seven_bit_83_entropy']=entropy(symbols[ok].astype(int),83)
    five=np.frombuffer(st['5trit_phase0_reverseFalse'],np.uint8)
    f['five_trit_entropy']=entropy(five,243)
    # Offset rule checks: constant/linear and maximum lag 1..16 correlation.
    for c0 in range(3):
        a=offset[c0*W:(c0+1)*W].astype(float)
        f[f'offset_linear_R2_{c0}']=float(np.corrcoef(a,np.arange(W))[0,1]**2)
        f[f'offset_max_abs_acf16_{c0}']=max(abs(float(np.corrcoef(a[:-k],a[k:])[0,1])) for k in range(1,17))
    return f,st,runs

def qr_views(residual):
    """Second-QR attempts: four views, five bit planes, both polarities, raw and 33x33 grid."""
    found=[];views=[residual[:,:,k] for k in range(3)]
    count=np.isfinite(residual).sum(2);agg=np.nansum(residual,2)/np.maximum(count,1);agg[count==0]=np.nan;views.append(agg)
    for vi,a in enumerate(views):
        a=np.where(np.isfinite(a),a,0).astype(np.uint8)
        for plane in ('nonzero',0,1,2,3):
            bit=a!=0 if plane=='nonzero' else ((a>>plane)&1).astype(bool)
            for mode in ('pixels','modules'):
                b=bit
                if mode=='modules':
                    b=bit[36:432,36:432].reshape(33,12,33,12).sum((1,3))>72
                    b=np.kron(np.pad(b,4,constant_values=False),np.ones((6,6),bool))
                for inv in (False,True):
                    gray=np.where(b^inv,0,255).astype(np.uint8)
                    hit=zxingcpp.read_barcode(gray)
                    if hit is not None:found.append({'view':vi,'plane':plane,'mode':mode,'inverse':inv,'bytes_hex':hit.bytes.hex(),'text':hit.text})
    return found
