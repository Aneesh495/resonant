from pathlib import Path
import json,struct,subprocess,tempfile,hashlib,shutil
root=Path(__file__).resolve().parents[1]
out=root/"build-demo";out.mkdir(exist_ok=True)
binary=root/"build-pages/resonant"
names="literal parameter add sub mul clip audio sine saw pulse triangle noise delay_read delay_write lowpass highpass bandpass saturate pan_left pan_right poly_sine poly_saw poly_pulse poly_triangle follower compressor gate delay_mod allpass output align convolve_short convolve_long room oversaturate limiter oversaturate_hq convolve_ir wavetable".split()
cases=[
 ("Constant folding","level=mul(0.5,0.5); a=audio(level); out(a);"),
 ("Runtime parameter","param level=0.2; a=audio(level); b=mul(a,0.5); out(b);"),
 ("Filter state","param cutoff=1200; a=audio(0.1); b=lowpass(a,cutoff,0.8); out(b);"),
 ("Stereo branching","param level=0.15; a=audio(level); l=mul(a,0.25); r=mul(a,0.75); out(l,r);"),
]
def sh(cmd):return subprocess.check_output([str(binary),*cmd],text=True,cwd=root).strip()
def summary(text):return {k:int(v) for k,v in (entry.split("=") for entry in text.split())}
rows=[]
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/"input.rpatch";b=Path(d)/"output.rbsc";b2=Path(d)/"second.rbsc"
    for label,src in cases:
        p.write_text(src)
        actual=summary(sh(["compile",str(p),str(b)]))
        again=summary(sh(["compile",str(p),str(b2)]))
        assert actual==again==summary(sh(["verify",str(b)]))
        data=b.read_bytes()
        assert data==b2.read_bytes()
        magic,version,registers,states,parameters,n,zero=struct.unpack_from("<4sHHHHII",data)
        assert magic==b"RBSC" and version==1 and zero==0 and len(data)==20+16*(states+parameters+n)
        for key,v in [("bytecode_version",version),("registers",registers),("states",states),("parameters",parameters),("instructions",n)]:assert actual[key]==v
        pc=20+16*(states+parameters)
        ins=[]
        for i in range(n):
            op,rate,dst,a,bv,c,slot,imm=struct.unpack_from("<BBHHHHHf",data,pc+16*i)
            assert op<len(names) and rate in (0,1)
            ins.append({"pc":i,"op":names[op],"rate":"audio" if rate else "control","dst":dst,"in":[a,bv,c],"slot":slot,"immediate":imm})
        rows.append({"label":label,"source":src,"summary":actual,"instructions":ins,"sha256":hashlib.sha256(data).hexdigest(),"bytes":data.hex()})
    p.write_text("out(a); a=add(b,1); b=mul(a,2);")
    rejected=subprocess.run([str(binary),"compile",str(p),str(Path(d)/"rejected.rbsc")],capture_output=True,text=True,cwd=root)
    assert rejected.returncode!=0
    # Capture only the failure fact, never fabricate or normalize the original diagnostic.
(out/"native.json").write_text(json.dumps({"cases":rows,"invalid_rejected":True},allow_nan=False),encoding="utf-8")
for name in ["index.html","style.css","app.mjs"]:shutil.copy(root/"pages-bytecode"/name,out/name)
print("Four actual original compiler/verify receipts; deterministic bytecode and independent record decode, invalid cycle rejected.")
