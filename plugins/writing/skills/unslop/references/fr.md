# French patterns

Apply these examples to French passages alongside the shared rules in [SKILL.md](../SKILL.md).
Numbers refer to the shared rule ids. French excerpts below are detection and rewrite examples;
the instructions remain in English. Match the author's register and preserve technical identifiers.
Treat expressions as contextual signals, not banned words. Preserve facts and meaningful uncertainty.

## Content and language

- **3. Participial commentary.** "permettant ainsi de...", "favorisant...", "garantissant...", "soulignant...", "mettant en lumière..." can append an unsupported benefit or interpretation. Delete empty commentary or explain the supported consequence. Keep "Le verrou empêche deux imports simultanés, évitant les doublons" when the source establishes that mechanism.
- **5. Vague sources.** "Les experts s'accordent à dire", "Selon plusieurs études", "Certains observateurs estiment". Name the source or delete the attribution.
- **7. Inflated vocabulary.** "un levier incontournable", "une avancée majeure", "un écosystème en constante évolution", "une synergie", "une approche innovante", "au cœur des enjeux". Name the action, actor, or result. Keep a term such as "écosystème" when it actually describes the relevant system.
- **8. Copula substitutes.** "constitue", "fait office de", "se positionne comme", "s'inscrit comme". Use "est" or "a" when the distinction adds no meaning. "Ce fichier constitue le registre des commandes" becomes "Ce fichier est le registre des commandes".
- **9. Negative parallelisms.** "Ce n'est pas seulement X, c'est Y", "Bien plus qu'un simple X". State the useful point directly.
- **11. Synonym cycling.** "compte", "portefeuille", "support financier" should not alternate when they all mean the same `Account`. Keep the domain term and exact identifier.
- **12. False ranges.** "De la qualité à l'innovation" describes no meaningful scale. Name the actual topics.

## Style and communication

- **14. Connector colons.** "Pour les équipes habituées aux scripts : le planificateur utilise des conditions" becomes "Le planificateur utilise des conditions" when the comparison adds no information. Keep a colon introducing a list or example.
- **16. Repeated inline headings.** "**Performance :** Les performances sont améliorées" repeats the label and gives no mechanism. Describe the supported change. "**Schéma TypeScript.** Les tables sont définies dans un fichier" names the item and adds detail.
- **17. Heading case.** "Comment Fonctionne L'Import" becomes "Comment fonctionne l'import". Preserve proper nouns and code identifiers.
- **19. Quote conventions.** Follow an explicit user or project typography convention, including French guillemets and typographic apostrophes when required. Otherwise use the shared straight-quote preference. Quote style alone is not an authorship signal.
- **20. Chatbot phrases.** "Bien sûr !", "Avec plaisir !", "J'espère que cela vous sera utile", "N'hésitez pas à me solliciter", "Voici une réponse complète et détaillée". Remove stock openings and closings that add no information.
- **22. Sycophancy.** "Excellente question !", "Vous avez tout à fait raison !" Respond to the substance without automatic praise.

## Filler and jargon

- **23. Empty framing.** Delete "Il convient de souligner que", "Il est important de noter que", "Force est de constater que" when the statement can stand on its own. "Dans le but de" becomes "Pour"; "en raison du fait que" becomes "parce que". Keep "afin de" when it expresses a useful purpose without padding.
- **24. Stacked hedging.** "Cela pourrait éventuellement peut-être réduire les erreurs" becomes "Cela pourrait réduire les erreurs". Keep "pourrait" if the result is unverified. "La CI n'a pas été exécutée" is a material limitation, not filler.
- **25. Generic endings.** "L'avenir s'annonce prometteur", "Une étape clé vers un avenir plus performant". State the source's actual next step or result, or end the text.
- **26. Metaphor nouns.** "levier", "socle", "vecteur", "boussole", "colonne vertébrale", "pierre angulaire" used as vague explanations. Name the component or mechanism. Keep a literal or established technical meaning.

## Plain speech

- **27. Feelings instead of behavior.** "une expérience fluide", "une solution robuste", "une gestion simplifiée" need the actual behavior. "L'import est simplifié" becomes "L'utilisateur choisit un fichier, puis vérifie les lignes avant l'enregistrement" only if the source establishes those steps. Never invent a mechanism or measurement to make a vague sentence concrete.
- **29. Passive constructions.** Look for "être + participe passé" when it expresses a passive action, not every adjective after "être". "Le fichier est analysé par le lecteur" becomes "Le lecteur analyse le fichier". Keep "Les données ont été supprimées" when the actor is unknown.
- **30. Weak verbs and adverbs.** "améliore considérablement", "optimise significativement", "fonctionne efficacement" need a concrete action or a supported measurement. Keep adverbs that change the contract, such as "uniquement" or "automatiquement".
- **31. Fancy synonyms and calques.** "procéder à l'analyse" becomes "analyser"; "effectuer une vérification" becomes "vérifier". Depending on the meaning, "adresser un problème" becomes "traiter un problème", "délivrer une fonctionnalité" becomes "livrer une fonctionnalité", and "faire sens" becomes "avoir du sens". Retain established project terminology, commands, paths, and API names.
- **32. Flourishes.** "Le code prend vie", "une mécanique bien huilée", "poser les jalons", "ouvrir de nouvelles perspectives". State the literal action or result. Preserve a metaphor when the user explicitly requests that style.
- **33. Telegraphic prose.** "Import KO → rollback, zéro écriture" becomes "Si l'import échoue, la transaction est annulée et aucune donnée n'est enregistrée" when that is the stated contract. Keep code, commands, and requested diagrams in their original format.
