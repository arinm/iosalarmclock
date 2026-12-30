# Punctual - App Store listing (v1.0.7, Italian / it)

Version 1.0.7 adds Italian (UI and listing). Translated by Claude, **not checked by a native speaker**:
get one pass from a native speaker before relying on it beyond a first test. UI words quoted here
match `l10n-1.0.7/it-1/2/3.json` (Salta oggi, Sì, saltala, No, tienila, Suona comunque, Suona tra,
Sono in piedi, Controllo risveglio).
Rules (guideline 2.3.7): no price, no discount, no "gratis" outside the description, no other platform names.

Character limits: name 30 · subtitle 30 · promo 170 · keywords 100 · description 4000.
Counts below were measured with Python `len()`. Keywords in UTF-8 bytes (`len(s.encode())`).

## App Name (30/30)
Punctual: sveglia intelligente

## Subtitle (29/30)
Tace nei festivi, poi riparte

## Promotional Text (149/170)
Conto alla rovescia su ogni sveglia, un preavviso prima che suoni e un tocco per saltare solo oggi: domani suona come sempre. Basata su AlarmKit di Apple.

## Keywords (99/100)
orologio,ferie,festività,calendario,promemoria,forte,suoneria,vacanze,ponte,mattina,allarme,lavoro

<!-- Name/subtitle words not repeated: sveglia, intelligente, festivi.
     From App Store autocomplete (store it, 24 Dec 2026): orologio ("orologio sveglia"), ferie ("ferie e permessi"),
     festività + calendario ("calendario festività"), promemoria ("promemoria con allarme"), forte ("sveglia forte"),
     suoneria ("suoneria sveglia"). Not from autocomplete: vacanze, ponte (days off), mattina, allarme, lavoro.
     "sveglia festivi" and "sveglia turni" returned no suggestions; no shift words (Punctual has no rotations).
     No "app", no brand names. -->

## Description (3840/4000)
Punctual è la sveglia intelligente che l’Orologio di Apple avrebbe dovuto avere. Vedi esattamente quando suonerà, ricevi un preavviso prima che lo faccia e salta un solo giorno: il giorno dopo la sveglia suona come sempre.

IL PROBLEMA DI OGNI APP SVEGLIA
iOS permette di saltare una sola sveglia: la sveglia Sonno. Per tutte le altre, un giorno libero ti lascia una sola scelta: disattivarla e sperare di ricordarti di riattivarla. Punctual dà a ogni sveglia il trattamento che Apple ha riservato a una sola.

SALTA OGGI, SENZA DIMENTICARE DOMANI
Un tocco salta solo lo squillo di oggi. La sveglia resta attiva per domani, lo vedi confermato in verde (“Non suona oggi · ancora attiva”) e se cambi idea c’è Annulla. Puoi saltare dalla scheda della sveglia, dalla notifica di preavviso o direttamente dalla schermata di blocco.

SAI SEMPRE QUANDO SUONA
Ogni sveglia mostra un conto alla rovescia in tempo reale (“Suona tra 7 h 42 min”), anche mentre stai ancora scegliendo l’ora. Basta calcoli a mente a mezzanotte.

UN PREAVVISO PRIMA CHE SUONI
Una notifica prima di ogni sveglia, con il pulsante per saltarla. Decidi dal cuscino, prima che inizi a suonare.

SUONA ANCHE IN SILENZIOSO E IN FULL IMMERSION
Costruita su AlarmKit di Apple, Punctual suona proprio come l’Orologio di sistema, anche in modalità Silenzioso e durante una full immersion.

GRATIS PER SEMPRE
L’essenziale (sveglie illimitate, conto alla rovescia, preavviso, “Salta oggi” e posticipo con la durata che preferisci fino a 15 minuti) è gratis. Niente pubblicità. Niente account. Nessun tracciamento. Tutto resta sul tuo dispositivo.

PUNCTUAL PRO, QUANDO VUOI DI PIÙ
• Pausa ferie: silenzia le sveglie per un periodo; riprendono da sole
• Anticipo del preavviso personalizzato, preavvisi multipli e messaggi tuoi
• Posticipo più lungo: fino a 60 minuti, oltre il limite di sistema di 15
• Controllo risveglio: 5 minuti dopo che interrompi una sveglia, una notifica discreta ti chiede se sei in piedi. Tocca “Sono in piedi”, altrimenti la sveglia suona ancora una volta.
• Gruppi di sveglie: salta o metti in pausa un intero gruppo in un colpo
• Salto automatico dal calendario: gli eventi di tutto il giorno nei calendari che scegli fanno saltare la sveglia, con un avviso la sera prima e il pulsante “Suona comunque”
• Temi, colori, icone alternative dell’app
• Suoni personalizzati: importa il tuo audio per il preavviso e la sveglia

Paga come preferisci: ogni mese, ogni anno o una volta sola con l’acquisto “A vita”. Se non sopporti gli abbonamenti, “A vita” è tuo per sempre. Niente canone per una sveglia.

LA PRIVACY PRIMA DI TUTTO
Niente account, niente statistiche, nessun tracciamento. Le tue sveglie non lasciano mai il dispositivo.

UNA NOTA ONESTA SULL’AFFIDABILITÀ
Nessuna app sveglia può garantire che la sveglia suoni: alla fine è iOS a decidere quando scattano, e un telefono spento o scarico non può suonare affatto. Per tutto ciò che non puoi permetterti di perdere, imposta una seconda sveglia indipendente.

Richiede iOS 26 o versioni successive (Punctual si basa sul framework AlarmKit di Apple).

DETTAGLI DELL’ABBONAMENTO
Punctual Pro è disponibile come abbonamento mensile o annuale a rinnovo automatico, oppure come acquisto unico “A vita”. Il pagamento viene addebitato sul tuo account Apple alla conferma. L’abbonamento si rinnova automaticamente, a meno che il rinnovo automatico non venga disattivato almeno 24 ore prima della fine del periodo in corso; puoi gestirlo o annullarlo in qualsiasi momento nelle impostazioni del tuo account Apple. I prezzi aggiornati sono mostrati nell’app prima dell’acquisto.

Termini d’uso: https://punctualalarm.com/terms.html
Informativa sulla privacy: https://punctualalarm.com/privacy.html
Supporto e FAQ: https://punctualalarm.com/support.html

Domande? contact@arinitsolutions.com · punctualalarm.com

## What's New (v1.0.7)
Punctual ora parla italiano: sveglie, notifiche, widget e schermata di blocco. Se preferisci un’altra lingua, puoi sceglierla quando vuoi nelle Impostazioni di Punctual.

## What's New (confirmation, postponed)
Saltare la sveglia di oggi ora richiede un attimo di attenzione in più, ed è un bene. Finora bastava un tocco assonnato su “Salta oggi” nella notifica di preavviso o nella schermata di blocco per ritrovarti senza sveglia. Adesso Punctual prima te lo chiede: tocca “Sì, saltala”, oppure “No, tienila” e la sveglia suona come previsto. Su Apple Watch basta ancora un solo tocco.

## Other ASC fields
- Primary category: Utilities · Secondary: Lifestyle
- Age rating: 4+
- Marketing URL: https://punctualalarm.com/
- Support URL: https://punctualalarm.com/support.html
- Privacy Policy URL: https://punctualalarm.com/privacy.html

## Screenshot captions (it)
See `l10n-1.0.7/it-captions.json`.
