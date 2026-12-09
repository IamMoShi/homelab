
## Create a key

> For the HomeLab I use a key which is dedicated in order to avoid big leakage if one of my key is spoiled. 

To create a key on a subdirectory of .ssh :

``` Bash
ssh-keygen -t ed25519 -f ~/.ssh/homelab -C "homelab"
```

Adding a passphrase is a good practice to reinforce security. Even when the private key is leaked, the attacker can't use it without the passphrase.