# HyprClip

Gestionnaire GTK4 d’historique du presse-papiers pour Wayland et Hyprland,
basé sur `cliphist`.

## Fonctions

- Historique de texte et d’images ;
- recherche ;
- copie et suppression d’éléments ;
- favoris persistants ;
- effacement complet de l’historique ;
- limite de confidentialité configurée à 100 entrées ;
- services systemd utilisateur pour surveiller automatiquement le presse-papiers.

## Installation sur Arch Linux

```bash
yay -S hyprclip-git
```

Les dépendances `cliphist` et `wl-clipboard` sont installées automatiquement.

## Utilisation

Lancez l’application :

```bash
hyprclip
```

Au premier lancement, cliquez sur :

```text
Install clipboard watchers
```

Cela active la surveillance automatique des copies de texte et d’images. Vous
pouvez ensuite copier normalement dans n’importe quelle application et ouvrir
HyprClip pour rechercher, copier ou mettre un élément en favori.

Raccourci Hyprland conseillé :

```ini
bind = SUPER, V, exec, hyprclip
```
