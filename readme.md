
# Dolphin

Script python qui déploie une **interface conversationnelle** qui intègre une **imprimante thermique** POS5890K et une page web servie localement. À travers l'utilisation de **Ollama** (et par défaut avec le modèle doplhin-phi:2.7b), le serveur HTTP répond aux questions de l'utilisateur par des textes imprimé sur du papier thermique. Le script lance un serveur http sur l'ordinateur local qui permet à l'utilisateur d'écrire une question.

Ce script a été réalisé dans le cadre du **MRC "Praxis critique de l'IA"** organisé par le Méridien Numérique de l'EnsAD et mené au lan sous la direction d'[Olivain Porry](http://olivain.art/).


---

# Matériel

* Imprimante thermique POS5890K
* RAM/VRAM > 6GB 

---

# 1 - Installation

Installer python3 et les outils nécessaires :

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv -y
```

Créer un environnement virtuel :

```bash
python3 -m venv venv
source venv/bin/activate
```

Mettre à jour le gestionnaire de paquets :

```bash
pip install --upgrade pip
```

Activer l'environnement `venv` :

```bash
source venv/bin/activate
```
Installer les librairies :

```bash
pip install flask flask-session requests python-escpos pillow pyphen
```

---

# 2. Installer Ollama et dolphin-phi:2.7b

Installer Ollama :

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

Télécharger dolphin-phi avec Ollama :

```bash
ollama pull dolphin-phi:2.7b
```

Vérifier la liste des modèles :

```bash
ollama ls
```

Lancer le serveur Ollama :

```bash
ollama serve
```

---

# 2. Installer l’imprimante POS5890K

## Trouver le device

```bash
ls /dev/usb/
```

Sortie attendue :

```
lp0
```

## Donner les permissions

Ajouter l’utilisateur au groupe `lp` :

```bash
sudo usermod -aG lp $USER
```

Modifier les droits sur l'imprimante :

```bash
sudo chmod a+w /dev/usb/lp0
```

---

# 3. Lancer le script

```bash
source venv/bin/activate
python3 dolphin.py
```
---

# 4. Configuration

Changer de modèle :

```python
MODEL_NAME = "llama3:8b"
```

Changer d’hôte Ollama :

```python
OLLAMA_IP = "192.168.1.50"
```

---
