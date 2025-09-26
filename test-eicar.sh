#!/bin/bash
cat > eicar.com <<'EICAR'
X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*
EICAR
curl -F "file=@eicar.com" http://localhost:8000/scan
