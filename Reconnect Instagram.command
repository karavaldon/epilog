#!/bin/bash
# Double-click to renew Epilog’s Instagram connection (opens in Terminal).
"$(dirname "$0")/setup.sh" reconnect
echo
read -n 1 -s -r -p "Press any key to close this window."
