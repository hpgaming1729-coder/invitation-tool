# Invitation names

A small page that writes guest names onto a wedding invitation PDF. Everything runs in the browser; guest names are never uploaded.

The card itself is stored encrypted in `card.bin` and is unlocked with the username and password.

To rebuild: `build/build.py` prepares the card from the original PDF, then `build/lock.js` encrypts it.
