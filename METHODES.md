# Méthodes et limites (français)

Trois niveaux de preuve restent distincts : enregistrements de localisation de Guichet-Emplois, profils professionnels du SIPeC/OaSIS et estimations générales de l'Enquête sur la population active. Une cote de compétence n'est pas une exigence exprimée par un employeur. Le titre d'un poste ne décrit pas toutes ses tâches.

Les ressources officielles sont découvertes par les catalogues CKAN et le service Web de Statistique Canada. Chaque entrée conserve URL, identifiant, taille et empreinte SHA256. Les formats sont vérifiés explicitement. Une modification de schéma ou une clé dupliquée bloque la construction. Les valeurs manquantes ne deviennent jamais zéro.

Les comptes utilisent uniquement l'édition anglaise. L'édition française n'ajoute pas d'emplois; elle n'établit pas la langue de l'annonce. Les sources directes et externes sont distinguées. Une signature répétée signale une vérification possible et ne déclenche aucune suppression automatique.

Les concepts bilingues sont reliés par leur code officiel exact. Un concept sans correspondance reste non traduit. Les sous-profils professionnels sont conservés; leurs cotes ordinales ne sont pas moyennées en une mesure inventée de demande.

Deux diagnostics lexicaux comparent des représentations TF-IDF de mots et de caractères. Le premier utilise des titres réels et les codes CNP fournis par la source, sans validation humaine indépendante. Le second utilise les définitions officielles comme requêtes et les seuls libellés comme index. Les résultats, y compris les erreurs, sont conservés. Ils ne mesurent ni l'extraction des compétences dans les exigences d'emploi ni les performances d'un LLM.

Les comparaisons de l'EPA fixent l'âge, le genre total et la désaisonnalisation. Les variations des taux sont exprimées en points de pourcentage. Aucune inférence causale ni conclusion de significativité n'est formulée. Les taux provinciaux ne sont pas transformés en emploi par profession.

Le projet a été réalisé avec l'aide d'OpenAI Codex. Les contrôles automatisés et les choix analytiques sont documentés. Les étiquettes issues des sources officielles ne constituent pas des annotations humaines indépendantes. Aucune validation experte externe n'est revendiquée.

## Audit de réplication géographique

La signature combine intitulé original, CNP, province, première date d'affichage, période et bornes de rémunération. La ville est exclue; plusieurs ouvertures légitimes peuvent donc partager une signature. Il ne s'agit pas d'un identifiant de poste vacant distinct.

Les regroupements par intitulé externe conservent nombres de libellés de ville et de provinces, dates, CNP et rémunérations. Ces champs n'identifient ni annonceur ni flux de diffusion. Le facteur novembre/octobre est de 10,3; celui de novembre/septembre est de 12,1. La part de 90,0 % utilise les seuls enregistrements externes de novembre comme dénominateur.

Un script indépendant relit les fichiers sources anglais sans utiliser le normaliseur de production, puis une requête SQL reproduit les regroupements. Les empreintes des sources et les résultats sont enregistrés. Les candidats de similarité nulle sont exclus du classement lexical et ne reçoivent aucun crédit de rang réciproque.

## Signatures propres à chaque édition

La signature utilise l'intitulé original fourni dans chaque édition, sans identifiant conceptuel indépendant de la langue. Pour septembre, les deux éditions comptent 890 enregistrements, mais 837 signatures en anglais et 853 en français. Les intitulés diffèrent; aucune clé d'annonce bilingue n'a été validée. Les décomptes restent donc propres à chaque édition.

Parmi les dix intitulés externes fortement répliqués en novembre, neuf affichent 50 dollars par heure et celui du commerce électronique, 25 dollars. Le taux est constant par intitulé, pas commun aux dix.

Le champ `uses_production_normalizer: false` indique que le recomptage relit les sources par un autre calcul et vérifie ensuite les comptes en SQL. Il ne signifie pas qu'une validation humaine indépendante a eu lieu.

Les URL sources peuvent ultérieurement fournir des octets corrigés. Les empreintes détectent ce changement. Les instantanés traités et SQLite permettent de reproduire les analyses hors ligne; une reconstruction complète nécessite la conservation séparée des octets sources initiaux.
