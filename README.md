# LogToIssue

**GitHub description** · Offline Python CLI that turns Docker Compose errors into Markdown help requests for review.

**Avant** · Exemple synthétique tiré de `exemple.log`

```text
error while interpolating services.api.environment: required variable DB_PASSWORD is missing a value: contact équipe@example.invalid
```

**Après** · Le brouillon porte le titre « Docker Compose — Variable obligatoire manquante » et conserve cet indice :

```text
required variable DB_PASSWORD is missing a value
```

Pour voir le brouillon complet en français et en anglais, ouvrez PowerShell ou un terminal dans le dossier extrait et lancez :

```powershell
python logtoissue.py --demo
```

Python 3.8 ou plus récent suffit. Si Windows fournit le lanceur `py`, remplacez `python` par `py -3`. La démo fonctionne hors ligne, sans Docker ni compte.

## Traiter un journal ou lancer les tests

```powershell
python logtoissue.py exemple.log
python logtoissue.py --lang en exemple.log
python -c "print('listen tcp :8080: bind: address already in use')" | python logtoissue.py
python logtoissue.py exemple.log --output brouillon.md
python -m unittest -v
```

Par défaut le brouillon va sur la sortie standard. L’option `--output` crée un fichier UTF-8 et refuse d’écraser un fichier existant. Pour un journal avec accents, privilégiez le fichier original car le pipeline PowerShell peut réencoder le texte. La lecture automatique accepte UTF-8 avec ou sans BOM, UTF-16 avec BOM et, en dernier recours, Windows-1252. Utilisez `--encoding cp850` pour un journal OEM de cette page de codes. Limite par entrée : 2 Mio.

## Confidentialité et limites

La CLI traite uniquement le fichier fourni ou l’entrée standard. Elle n’ouvre aucune connexion, ne consulte ni historique, ni profil, ni fichier d’environnement, et n’accède pas au presse-papiers. Les vérifications proposées restent manuelles. Utilisez des fichiers sur disque local pour travailler hors ligne.

L’extrait est filtré par liste autorisée : seules les expressions diagnostiques reconnues et le nom syntaxiquement valide d’une variable obligatoire sont repris. Valeurs, e-mails, chemins et texte libre sont écartés, y compris lorsque la cause reste inconnue. Un nom de variable peut lui-même révéler un détail interne. Relisez le titre, l’extrait et vos ajouts avant tout partage.

La détection repose sur des messages Docker Compose principalement en anglais. Un message reformulé, traduit ou tronqué peut rester inconnu. Des signatures de plusieurs familles donnent aussi « cause inconnue ». Une signature citée dans un message peut entraîner un faux positif. La CLI ne vérifie pas l’état réel du moteur ou des ports.

## Exemple complet en français

Entrée synthétique : `error while interpolating services.api.environment: required variable DB_PASSWORD is missing a value: contact équipe@example.invalid`

````markdown
# Docker Compose — Variable obligatoire manquante

## Extrait filtré

```text
required variable DB_PASSWORD is missing a value
```

## Cause probable

Compose ne trouve pas de valeur pour une variable obligatoire.

## Prochaine vérification

Vérifier dans le fichier Compose le nom de la variable et si une valeur vide est autorisée.

## Ce que j’ai essayé

À compléter.

> Relisez avant partage. Le filtrage ne garantit pas l’anonymat.
````

## Complete English example

Synthetic input: `error while interpolating services.api.environment: required variable DB_PASSWORD is missing a value: contact équipe@example.invalid`

````markdown
# Docker Compose — Required variable missing

## Filtered excerpt

```text
required variable DB_PASSWORD is missing a value
```

## Probable cause

Compose cannot find a value for a required variable.

## Next check

Check the variable name in the Compose file and whether an empty value is allowed.

## What I tried

To complete.

> Review before sharing. Filtering cannot guarantee anonymity.
````

## Proposition de licence à valider

MIT est proposée pour LogToIssue. Avant publication, la personne habilitée devra confirmer le choix et les mentions de droit d’auteur à inclure. La décision reste ouverte.
