#!/bin/bash
# Single-container protocol trace. No real TPM, network peer or manufacturer certificate.
set -euo pipefail
umask 077
if [[ ! -f /.dockerenv || -e /dev/tpm0 || -e /dev/tpmrm0 ]]; then
    echo "Use the documented disposable Docker container, without a TPM device." >&2
    exit 1
fi
work=$(mktemp -d /tmp/quote.XXXXXXXX)
cd "$work"
mkdir state device verifier wire
export TPM2TOOLS_TCTI=swtpm:host=127.0.0.1,port=2321
swtpm socket --tpm2 --tpmstate dir=state \
  --server type=tcp,port=2321,bindaddr=127.0.0.1 \
  --ctrl type=tcp,port=2322,bindaddr=127.0.0.1 --flags not-need-init &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
ready=no
for i in {1..60}; do
    kill -0 "$pid"
    if tpm2_startup -c 2>startup.log; then ready=yes; break; fi
    sleep 0.05
done
[[ $ready == yes ]] || { cat startup.log; exit 1; }
kill -0 "$pid"
tpm2_getcap properties-fixed >device/properties
tpm2_quote -v

# 1. Provision a lab identity. The verifier pins this EK locally BEFORE enrollment.
# Production needs an independently trusted EK, approved templates and asset binding.
ek=0x81010001
tpm2_createek -Q -G rsa -c "$ek" -u device/ek.pub
cp device/ek.pub verifier/pinned.ek
tpm2_createak -Q -C "$ek" -G rsa -g sha256 -s rsassa \
    -c device/ak.ctx -u wire/ak.pub -n device/ak.name
tpm2_flushcontext -t
# Recompute Name using the marshaled TPMT_PUBLIC (skip TPM2B length).
name=$(python3 - <<'PY'
from hashlib import sha256
from pathlib import Path
b=Path('wire/ak.pub').read_bytes()
if int.from_bytes(b[:2],'big')!=len(b)-2 or b[2:6]!=bytes.fromhex('0001000b'):
    raise SystemExit('expected RSA / SHA-256')
attrs=int.from_bytes(b[6:10],'big')
if (attrs & 0x70032)!=0x50032:
    raise SystemExit('expected restricted, signing, fixedTPM, fixedParent, sensitiveDataOrigin')
print('000b'+sha256(b[2:]).hexdigest())
PY
)
# 2. Verifier -> device: an activation challenge, not a Quote nonce.
openssl rand -out verifier/secret 32
tpm2_makecredential -Q -T none -u verifier/pinned.ek -n "$name" \
    -s verifier/secret -o wire/credential
tpm2_startauthsession --policy-session -S device/session
tpm2_policysecret -Q -S device/session -c e
tpm2_activatecredential -Q -c device/ak.ctx -C "$ek" \
    -P session:device/session -i wire/credential -o device/recovered
tpm2_flushcontext device/session
tpm2_flushcontext -t
# Exchange a proof instead of the raw secret. Lab directories simulate protocol roles.
proof() {
    python3 -c 'import hmac,sys; print(hmac.digest(open(sys.argv[1],"rb").read(),b"enroll-v1"+bytes.fromhex(sys.argv[2]),"sha256").hex())' "$1" "$name"
}
proof device/recovered >wire/proof
proof verifier/secret >verifier/expected
cmp wire/proof verifier/expected
cp wire/ak.pub verifier/enrolled.ak
echo "ENROLLED: activation proof matches"

# 3. This mock device starts at 32 zero bytes and measures one synthetic event.
extend() {
    local digest
    digest=$(printf %s "$1" | openssl dgst -sha256 -r | cut -d' ' -f1)
    tpm2_pcrextend "16:sha256=$digest"
}
issue() {
    openssl rand -out verifier/nonce 32
    cp verifier/nonce wire/challenge
}
quote() {
    tpm2_quote -Q -c device/ak.ctx -l sha256:16 -g sha256 \
      -q wire/challenge -m wire/msg -s wire/sig -o wire/pcrs
    tpm2_flushcontext -t
}
check() {
    tpm2_checkquote -Q -u verifier/enrolled.ak -m wire/msg -s wire/sig \
      -g sha256 -q verifier/nonce -f wire/pcrs
}
# Check signed selection and compare signed digest against an independent policy.
# Strictly for this lab's single SHA-256 bank, PCR 16, RSA/SHA-256 AK.
policy() {
    python3 - <<'PY'
from hashlib import sha256
from io import BytesIO
from pathlib import Path
r=BytesIO(Path('wire/msg').read_bytes())
def take(n):
    data=r.read(n)
    if len(data)!=n: raise SystemExit('truncated')
    return data
def sized(): return take(int.from_bytes(take(2),'big'))
if take(6)!=bytes.fromhex('ff5443478018'): raise SystemExit('not a TPM Quote')
sized()  # qualifiedSigner
if sized()!=Path('verifier/nonce').read_bytes(): raise SystemExit('wrong challenge')
take(17+8)  # TPMS_CLOCK_INFO and firmwareVersion
if take(10)!=bytes.fromhex('00000001 000b 03 000001'): raise SystemExit('wrong PCR selection')
actual=sized()
if len(actual)!=32 or r.read(): raise SystemExit('invalid digest encoding')
H=lambda v:sha256(v).digest()
expected=H(H(bytes(32)+H(b'boot:v1')))
print('signed pcrDigest:',actual.hex())
if actual!=expected: raise SystemExit(42)
PY
}
extend 'boot:v1'
issue
quote
check
policy
echo "ACCEPT: signature, nonce, selection and reference match"

# 4. Old evidence under a fresh challenge must fail; control check isolates nonce.
cp verifier/nonce verifier/previous
issue
if check >verifier/replay.log 2>&1; then echo "Unexpected replay success"; exit 1; fi
tpm2_checkquote -Q -u verifier/enrolled.ak -m wire/msg -s wire/sig \
    -g sha256 -q verifier/previous -f wire/pcrs
echo "REJECT: replay under a new nonce"
extend 'extra'
quote
check
rc=0
policy || rc=$?
if [[ "$rc" != 42 ]]; then echo "Expected a policy mismatch, got $rc"; exit 1; fi
echo "REJECT: fresh valid Quote, unexpected PCR digest"
