#laptop

```table-of-contents
title: 
style: nestedList # TOC style (nestedList|nestedOrderedList|inlineFirstLevel)
minLevel: 0 # Include headings from the specified level
maxLevel: 0 # Include headings up to the specified level
include: 
exclude: 
includeLinks: true # Make headings clickable
hideWhenEmpty: false # Hide TOC if no headings are found
debugInConsole: false # Print debug info in Obsidian console
```


## Wifi setup

Wifi setup isn't recomanded by Proxmox and needs packets installation and so needs an internet connexion.

> Using a USB to ethernet adapter seems works fine and is a cheap round about to avoid WiFi issues when the devices doesn't have an internet connexion.


## Disable sleep when close

Ansible script : [proxmox-lid](proxmox-lid.yml)

> **Warning**
>  This script is specific to some AMD laptop and might not work on other laptops.
