# Eén projectcontract, drie soorten updates

`VERSION` is de versiebron. `turbo-project.json.version` wordt gegenereerd met `python tools/project_contract.py sync <projectmap>`; CI controleert verschillen. Runtime, deployment en opslag zijn objecten. Bestaande projectspecifieke velden blijven behouden.

Gebruik de composite actions uit deze repository op een vast commit-SHA. Kopieer de implementatie niet naar ieder project.

## Android

Een normale testbuild levert een duidelijk gemarkeerde debug-APK op. Een afzonderlijke releaseworkflow bouwt een niet-debuggable APK en gebruikt de gedeelde `android-release` action. Die controleert pakketnaam, versie, handtekening en SHA-256 voordat `update.json` gepubliceerd wordt.

Benodigde repositorysecrets: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`. Gebruik de bestaande signing key; maak niet voor iedere build een nieuwe sleutel. Sleutels en wachtwoorden horen niet in Git. Verwijderen uit de huidige branch wist de Git-historie niet.

Versiecode: `major * 1000000 + minor * 1000 + patch`, met minor/patch maximaal 999. Voorwaarde: de uitkomst moet hoger zijn dan eerdere toestelversies. Pakketnaam en certificaat moeten overeenkomen. Een historisch geïnstalleerde debug-app kan niet automatisch naar een anders ondertekende release overstappen. Exporteer eerst gegevens; verwijder nooit automatisch de bestaande app.

Een APK plus `update.json` is één release. De launcher controleert daadwerkelijk geïnstalleerde versies en verifieert het pakket voor installatie. Android blijft verantwoordelijk voor toestemming en installatie. Privéreleases vereisen leesrechten; er staat geen ingebouwd GitHub-token in een app.

## Webapps

Publiceer de webassets vanuit één bron. Een service worker bewaart een complete versie; pas een nieuwe versie toe nadat wijzigingen zijn opgeslagen. Cache alleen binnen de eigen scope en verwijder alleen eigen caches. Bestaande lokale gegevens worden niet gewist bij een software-update.

## Configuratie

Instellingen en inhoud kunnen als versiegebonden JSON via HTTPS geladen worden. Controleer het schema, grenzen en compatibiliteit voordat de bestaande lokale configuratie wordt vervangen. Bij netwerkfouten blijft de laatst geldige configuratie beschikbaar. Download geen uitvoerbare code als configuratie.

## Gedeelde webmodules

`shared/web` is de bron voor de JSON-back-up, gevalideerde runtimeconfiguratie en basisbediening. De bestanden onder `shared/` in een app zijn gegenereerde, vastgepinde kopieën voor offlinegebruik. Bewerk alleen de bron en voer `tools/sync_shared_web.py <app-webroot>/shared` uit. De gedeelde CI-action controleert de exacte bytes voordat een webbuild wordt gestempeld met VERSION en de echte GitHub-commit. Apps houden een eigen validator voor hun gebruikersgegevens en een eigen uitstraling.
