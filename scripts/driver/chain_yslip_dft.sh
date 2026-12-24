#!/bin/bash
cd $PROJECT_ROOT/PZn_Data
# 1) wait for MLIP y-slip dimer relax
for i in $(seq 1 120); do
  [ -z "$(squeue -j 17170117 -h -o %T 2>/dev/null)" ] && break; sleep 60
done
echo "=== MLIP y-slip dimer relax done $(date) ==="
grep "^\[eclipsed" results/VERIFY_yslip_dimer/relax.log
# 2) make DFT .com for d3.40 and d4.00
/usrpython3 - <<'PY'
def read_extxyz(p):
    L=open(p).read().splitlines();n=int(L[0]);e=[];x=[]
    for ln in L[2:2+n]:
        s=ln.split();e.append(s[0]);x.append([float(s[1]),float(s[2]),float(s[3])])
    return e,x
HDR=lambda chk:f"%chk={chk}.chk\n%mem=64GB\n%nprocshared=32\n"
for d in ["3.40","4.00"]:
    e,x=read_extxyz(f"results/VERIFY_yslip_dimer/relaxed_d{d}.xyz")
    base=f"dimer_yslip_sp_d{d}"
    with open(f"DFT_validation/{base}.com","w") as f:
        f.write(HDR(base)+"# wb97xd/cc-pVDZ scrf=(iefpcm,solvent=thf)\n\nPZn y-slip dimer SP @ "+d+" A (MLIP-relaxed)\n\n0 1\n")
        for sym,(a,b,c) in zip(e,x): f.write(f" {sym:2s} {a:14.8f} {b:14.8f} {c:14.8f}\n")
        f.write("\n")
    print("wrote DFT_validation/"+base+".com",len(e),"atoms")
PY
# 3) submit DFT SPs to general on newest CPU families
cd DFT_validation
CON="cpu_family:icelake|cpu_family:cascadelake|cpu_family:skylake"
for f in dimer_yslip_sp_d3.40 dimer_yslip_sp_d4.00; do
  J=$(sbatch --parsable --job-name=g16_$f --partition=general --qos=long --constraint="$CON" \
       --cpus-per-task=32 --mem=170G --time=48:00:00 submit_gaussian_com.sh $PWD/$f.com)
  echo "submitted $f -> $J"
done
echo "=== y-slip DFT SPs submitted $(date) ==="
