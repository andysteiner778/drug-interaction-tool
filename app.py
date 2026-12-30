import os

from flask import Flask

app = Flask(__name__)

html = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="Check the safety level of mixing two drugs, with harm-reduction details for every combination.">
  <title>Drug Interaction Checker</title>
  <style>
    :root {
      --bg-top: #001f3f;
      --bg-bottom: #0074D9;
      --text: #f4f7fb;
      --card: rgba(255, 255, 255, 0.08);
      --card-border: rgba(255, 255, 255, 0.16);
      --risk-deadly: #ef4444;
      --risk-unsafe: #f97316;
      --risk-caution: #fbbf24;
      --risk-low: #34d399;
      --risk-unknown: #94a3b8;
    }

    * {
      box-sizing: border-box;
    }

    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
      background: linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%) fixed;
      color: var(--text);
      min-height: 100vh;
      line-height: 1.4;
    }

    .container {
      max-width: 900px;
      margin: 0 auto;
      padding: 36px 20px 48px;
      text-align: center;
    }

    h1 {
      margin: 0 0 10px;
      font-size: clamp(2rem, 5vw, 3rem);
      font-weight: 800;
      letter-spacing: -0.02em;
      text-shadow: 0 2px 12px rgba(0, 0, 0, 0.35);
    }

    .question {
      font-size: 1.3em;
      margin: 0 0 26px;
      color: rgba(255, 255, 255, 0.92);
    }

    .question span {
      font-weight: 700;
      color: #fff;
      border-bottom: 2px dashed rgba(255, 255, 255, 0.55);
      padding: 0 3px;
    }

    .visually-hidden {
      position: absolute;
      width: 1px;
      height: 1px;
      margin: -1px;
      padding: 0;
      overflow: hidden;
      clip: rect(0 0 0 0);
      white-space: nowrap;
      border: 0;
    }

    /* Inputs */
    .inputs {
      margin-bottom: 22px;
    }

    .inputs input {
      padding: 12px 16px;
      font-size: 1em;
      width: 90%;
      max-width: 300px;
      margin: 8px;
      background: rgba(255, 255, 255, 0.95);
      color: #16283a;
      border: 2px solid transparent;
      border-radius: 10px;
      transition: border-color 0.2s, box-shadow 0.2s;
    }

    .inputs input:focus {
      outline: none;
      border-color: #7cc0ff;
      box-shadow: 0 0 0 3px rgba(124, 192, 255, 0.3);
    }

    /* Word bank */
    .word-bank {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 10px;
      margin-bottom: 26px;
    }

    .word-bank button {
      padding: 10px 18px;
      font-size: 0.95em;
      font-weight: 600;
      color: #12314e;
      background: rgba(255, 255, 255, 0.92);
      border: 2px solid transparent;
      border-radius: 999px;
      cursor: pointer;
      transition: transform 0.15s, box-shadow 0.15s, background 0.15s, color 0.15s;
    }

    .word-bank button:hover,
    .word-bank button:focus-visible {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }

    .word-bank button:focus-visible {
      outline: 2px solid #7cc0ff;
      outline-offset: 2px;
    }

    .word-bank button.active {
      background: #062b47;
      color: #fff;
      border-color: #66b8ff;
      box-shadow: 0 0 0 3px rgba(102, 184, 255, 0.25);
    }

    /* Mix button */
    .mix-button-wrapper {
      margin-bottom: 30px;
    }

    .mix-button {
      padding: 14px 52px;
      font-size: 1.15em;
      font-weight: 700;
      color: rgba(255, 255, 255, 0.55);
      background: rgba(255, 255, 255, 0.22);
      border: none;
      border-radius: 999px;
      cursor: not-allowed;
      transition: background 0.2s, transform 0.15s, box-shadow 0.2s, color 0.2s;
    }

    .mix-button.enabled {
      background: #22c55e;
      color: #fff;
      cursor: pointer;
      box-shadow: 0 4px 16px rgba(34, 197, 94, 0.4);
    }

    .mix-button.enabled:hover {
      background: #1eb154;
      transform: translateY(-1px);
    }

    /* Risk key (legend) */
    .risk-key {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 14px 26px;
      width: fit-content;
      max-width: 100%;
      margin: 0 auto;
      padding: 14px 26px;
      background: var(--card);
      border: 1px solid var(--card-border);
      border-radius: 14px;
    }

    .risk-item {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .color-box {
      width: 16px;
      height: 16px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    .risk-low     { background: var(--risk-low); }
    .risk-caution { background: var(--risk-caution); }
    .risk-unsafe  { background: var(--risk-unsafe); }
    .risk-deadly  { background: var(--risk-deadly); }

    .risk-label {
      font-size: 0.9em;
    }

    /* Footer */
    footer {
      max-width: 640px;
      margin: 40px auto 0;
      font-size: 0.85em;
      line-height: 1.55;
      color: rgba(255, 255, 255, 0.7);
    }

    footer .sources {
      margin-top: 14px;
      font-size: 1.05em;
    }

    footer a {
      color: #fff;
    }

    /* Modal */
    .modal {
      display: none;
      position: fixed;
      inset: 0;
      z-index: 10;
      background: rgba(0, 10, 25, 0.65);
      padding: 20px;
      overflow: auto;
    }

    .modal.open {
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .modal-content {
      position: relative;
      width: 100%;
      max-width: 520px;
      padding: 30px 26px 26px;
      background: #0f1b2d;
      color: #fff;
      text-align: center;
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-top: 6px solid var(--level-color, var(--risk-unknown));
      border-radius: 16px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
      animation: modalIn 0.25s ease-out;
    }

    @keyframes modalIn {
      from { opacity: 0; transform: translateY(12px) scale(0.97); }
      to   { opacity: 1; transform: none; }
    }

    .modal-content.level-deadly  { --level-color: var(--risk-deadly); }
    .modal-content.level-unsafe  { --level-color: var(--risk-unsafe); }
    .modal-content.level-caution { --level-color: var(--risk-caution); }
    .modal-content.level-low     { --level-color: var(--risk-low); }
    .modal-content.level-unknown { --level-color: var(--risk-unknown); }

    #resultTitle {
      margin: 4px 0 12px;
      font-size: 1.6em;
      color: var(--level-color, #fff);
    }

    #resultDescription {
      margin: 0 0 6px;
      line-height: 1.55;
    }

    .modal .close {
      position: absolute;
      top: 10px;
      right: 12px;
      padding: 4px 8px;
      font-size: 26px;
      line-height: 1;
      color: #9fb3c8;
      background: none;
      border: none;
      cursor: pointer;
    }

    .modal .close:hover {
      color: #fff;
    }

    #learnMoreButton {
      margin-top: 12px;
      padding: 9px 24px;
      font-size: 0.95em;
      font-weight: 600;
      color: #fff;
      background: #2563eb;
      border: none;
      border-radius: 999px;
      cursor: pointer;
      transition: background 0.2s;
    }

    #learnMoreButton:hover {
      background: #1d4ed8;
    }

    #moreInfo {
      display: none;
      margin-top: 14px;
      padding: 14px 16px;
      text-align: left;
      line-height: 1.55;
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 10px;
    }

    /* Emoji effect overlay - sits above the card content but ignores the mouse */
    #effectOverlay {
      position: absolute;
      inset: 0;
      z-index: 5;
      pointer-events: none;
      overflow: visible;
      display: none;
    }

    .effect-item {
      position: absolute;
      font-size: 2em;
      animation: explodeFall 2s ease-out forwards;
    }

    @keyframes explodeFall {
      0%   { opacity: 1; transform: translate(0, 0) scale(1); }
      50%  { opacity: 1; transform: translate(var(--dx), var(--dy)) scale(1.5); }
      100% { opacity: 0; transform: translate(var(--dx2), 500px) scale(1); }
    }

    /* Small screens */
    @media (max-width: 600px) {
      .container {
        padding: 24px 14px 36px;
      }

      .question {
        font-size: 1.1em;
      }

      .word-bank button {
        padding: 9px 14px;
        font-size: 0.88em;
      }

      .mix-button {
        padding: 12px 40px;
        font-size: 1.05em;
      }

      .risk-key {
        gap: 10px 18px;
        padding: 12px 18px;
      }
    }
  </style>
</head>
<body>
  <main class="container">
    <h1>Drug Interaction Checker</h1>
    <p class="question">
      Is it safe to mix <span id="drug1Display">_____</span> and <span id="drug2Display">_____</span>?
    </p>

    <div class="inputs">
      <label class="visually-hidden" for="drug1Input">First drug</label>
      <input type="text" id="drug1Input" placeholder="Enter first drug" list="drugList" autocomplete="off">
      <label class="visually-hidden" for="drug2Input">Second drug</label>
      <input type="text" id="drug2Input" placeholder="Enter second drug" list="drugList" autocomplete="off">
      <datalist id="drugList">
        <option value="Alcohol">
        <option value="Opioids">
        <option value="Benzos">
        <option value="Caffeine">
        <option value="Adderall/Ritalin">
        <option value="Cocaine">
        <option value="MDMA">
        <option value="LSD">
        <option value="Mushrooms">
        <option value="Ketamine">
        <option value="Marijuana">
        <option value="MAOI">
        <option value="SSRI">
        <option value="Aspirin/Ibuprofen">
        <option value="Tylenol/Acetaminophen">
        <option value="Cough Medicine (DXM)">
      </datalist>
    </div>

    <div class="word-bank">
      <button type="button" data-drug="Alcohol">Alcohol</button>
      <button type="button" data-drug="Opioids">Opioids</button>
      <button type="button" data-drug="Benzos">Benzos</button>
      <button type="button" data-drug="Caffeine">Caffeine</button>
      <button type="button" data-drug="Adderall/Ritalin">Adderall/Ritalin</button>
      <button type="button" data-drug="Cocaine">Cocaine</button>
      <button type="button" data-drug="MDMA">MDMA</button>
      <button type="button" data-drug="LSD">LSD</button>
      <button type="button" data-drug="Mushrooms">Mushrooms</button>
      <button type="button" data-drug="Ketamine">Ketamine</button>
      <button type="button" data-drug="Marijuana">Marijuana</button>
      <button type="button" data-drug="MAOI">MAOI</button>
      <button type="button" data-drug="SSRI">SSRI</button>
      <button type="button" data-drug="Aspirin/Ibuprofen">Aspirin/Ibuprofen</button>
      <button type="button" data-drug="Tylenol/Acetaminophen">Tylenol/Acetaminophen</button>
      <button type="button" data-drug="Cough Medicine (DXM)">Cough Medicine (DXM)</button>
    </div>

    <div class="mix-button-wrapper">
      <button class="mix-button" id="mixButton" disabled>Mix</button>
    </div>

    <section class="risk-key" aria-label="Risk level legend">
      <div class="risk-item"><span class="color-box risk-low"></span><span class="risk-label">Low Risk &#9989;</span></div>
      <div class="risk-item"><span class="color-box risk-caution"></span><span class="risk-label">Caution &#9888;&#65039;</span></div>
      <div class="risk-item"><span class="color-box risk-unsafe"></span><span class="risk-label">Unsafe &#128556;</span></div>
      <div class="risk-item"><span class="color-box risk-deadly"></span><span class="risk-label">Deadly &#128128;</span></div>
    </section>

    <footer>
      DISCLAIMER! This application is NOT medical advice and is intended solely as a reference guide for drug interactions. Always consult a healthcare professional and do your own research! Website generated with the help of AI.
      <div class="sources">
        <a href="https://docs.google.com/document/d/1_e-qzwttlSmh6JQDMfVQoKMtm14tg0X_XCToiY_bP9I/edit?tab=t.0" target="_blank" rel="noopener noreferrer">Sources / Learn More</a>
      </div>
    </footer>
  </main>

  <div id="resultModal" class="modal" role="dialog" aria-modal="true" aria-labelledby="resultTitle">
    <div class="modal-content" id="modalContent">
      <div id="effectOverlay" aria-hidden="true"></div>
      <button class="close" id="closeModal" aria-label="Close">&times;</button>
      <h2 id="resultTitle"></h2>
      <p id="resultDescription"></p>
      <button id="learnMoreButton">Learn More</button>
      <div id="moreInfo"></div>
    </div>
  </div>

  <script>
    // ========================================================================
    // Drug interaction data - EDIT HERE to change ratings or text.
    //
    // Every unordered pair of drugs has exactly ONE entry, keyed by the two
    // display names sorted alphabetically and joined with "|". The app logs
    // a console warning on load if a key is missing or misspelled, so you
    // don't need to get the order right by hand - pairKey() handles it.
    //
    // level:   "deadly" | "unsafe" | "caution" | "low"
    // summary: short text shown in the result popup
    // detail:  longer text shown when "Learn More" is expanded
    //
    // Ratings follow common harm-reduction references (e.g. combination
    // charts and interaction checkers). Educational reference material,
    // not medical advice.
    // ========================================================================

    const DRUGS = [
      "Alcohol", "Opioids", "Benzos", "Caffeine", "Adderall/Ritalin", "Cocaine",
      "MDMA", "LSD", "Mushrooms", "Ketamine", "Marijuana", "MAOI", "SSRI",
      "Aspirin/Ibuprofen", "Tylenol/Acetaminophen", "Cough Medicine (DXM)"
    ];

    const INTERACTIONS = {
      // ---- Adderall/Ritalin (15 pairs) -----------------------------------------
      "Adderall/Ritalin|Alcohol": {
        level: "caution",
        summary: "Stimulants mask alcohol's depressant effects, making it easy to drink far more than intended.",
        detail: "You feel more sober than you actually are, which raises the risk of alcohol poisoning, accidents, and poor decisions. Judgment and coordination are still fully impaired even if you feel alert."
      },
      "Adderall/Ritalin|Aspirin/Ibuprofen": {
        level: "low",
        summary: "No significant interaction between prescription stimulants and NSAIDs like aspirin or ibuprofen.",
        detail: "These are generally safe to use together at normal doses. As always, follow the dosing directions for each."
      },
      "Adderall/Ritalin|Benzos": {
        level: "caution",
        summary: "These work against each other: benzos blunt the stimulant while the stimulant masks sedation.",
        detail: "The opposing effects can lead to taking more of either drug than intended. When the stimulant wears off first, the remaining benzodiazepine sedation can hit hard, impairing coordination and memory."
      },
      "Adderall/Ritalin|Caffeine": {
        level: "caution",
        summary: "Two stimulants add together, raising heart rate, blood pressure, and anxiety.",
        detail: "The combination commonly causes jitteriness, insomnia, and heart palpitations, especially at higher doses of either. People on prescription stimulants are usually advised to moderate caffeine."
      },
      "Adderall/Ritalin|Cocaine": {
        level: "unsafe",
        summary: "Two potent stimulants place a heavy combined load on the heart and blood vessels.",
        detail: "The risk of dangerously high blood pressure, arrhythmia, heart attack, and stroke rises sharply, especially at high doses or with any pre-existing heart condition."
      },
      "Adderall/Ritalin|Cough Medicine (DXM)": {
        level: "caution",
        summary: "Conflicting stimulant and dissociative effects can be unpredictable.",
        detail: "The combination can raise heart rate and blood pressure while impairing judgment and coordination. Watch for overstimulation, anxiety, and confusion."
      },
      "Adderall/Ritalin|Ketamine": {
        level: "unsafe",
        summary: "Mixing stimulants with ketamine can produce erratic cardiovascular and neurological effects.",
        detail: "The stimulant raises heart rate and blood pressure while ketamine distorts perception and coordination, increasing the risk of injury and unpredictable reactions."
      },
      "Adderall/Ritalin|LSD": {
        level: "caution",
        summary: "Stimulants raise heart rate and tend to push an LSD trip toward anxiety.",
        detail: "This combination increases the chance of racing thoughts, thought loops, and panic during the trip, and adds cardiovascular strain on top of LSD's own stimulation."
      },
      "Adderall/Ritalin|MAOI": {
        level: "deadly",
        summary: "MAOIs block the breakdown of stimulants, which can trigger a hypertensive crisis.",
        detail: "Blood pressure can spike to life-threatening levels, risking stroke, organ damage, or death. This combination is medically contraindicated - do not mix."
      },
      "Adderall/Ritalin|MDMA": {
        level: "caution",
        summary: "Two stimulants with overlapping effects strain the heart and increase overheating risk.",
        detail: "Amphetamines add to MDMA's cardiovascular load and can worsen the comedown and potential neurotoxicity without adding much to the experience. Stay cool and hydrated, and avoid redosing."
      },
      "Adderall/Ritalin|Marijuana": {
        level: "caution",
        summary: "Cannabis can amplify stimulant side effects like anxiety, paranoia, and racing heart.",
        detail: "Some people use cannabis to take the edge off stimulants, but it can just as easily trigger panic or an uncomfortably fast heartbeat, especially in higher doses."
      },
      "Adderall/Ritalin|Mushrooms": {
        level: "caution",
        summary: "Stimulants can push a mushroom trip toward overstimulation and anxiety.",
        detail: "The combination raises heart rate and can make the psychedelic experience feel frantic or panicked rather than manageable."
      },
      "Adderall/Ritalin|Opioids": {
        level: "unsafe",
        summary: "The stimulant masks opioid sedation, making it easier to take a dangerous opioid dose.",
        detail: "Because the warning signs of opioid overdose are hidden, users may redose. When the stimulant wears off first, the full depressant effect can surface at once, risking respiratory depression."
      },
      "Adderall/Ritalin|SSRI": {
        level: "unsafe",
        summary: "Combining stimulants with SSRIs raises serotonin levels and the risk of serotonin syndrome.",
        detail: "Doctors do sometimes prescribe these together under supervision, but high or recreational doses increase serotonin syndrome risk - watch for agitation, sweating, fever, muscle twitching, and rapid heart rate."
      },
      "Adderall/Ritalin|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No significant interaction between prescription stimulants and acetaminophen.",
        detail: "Generally safe together at recommended doses. Acetaminophen neither strengthens nor weakens stimulant effects."
      },

      // ---- Alcohol (14 pairs) ---------------------------------------------------
      "Alcohol|Aspirin/Ibuprofen": {
        level: "caution",
        summary: "Both irritate the stomach lining, increasing the risk of ulcers and stomach bleeding.",
        detail: "Occasional combined use is usually tolerated, but regular drinking plus regular NSAID use significantly raises the risk of gastrointestinal bleeding and kidney strain."
      },
      "Alcohol|Benzos": {
        level: "deadly",
        summary: "Both depress the central nervous system, leading to severe respiratory depression and coma.",
        detail: "This combination can cause extreme sedation, blackouts, and fatal respiratory failure - even at doses of each that would be survivable alone. It is one of the most common combinations in overdose deaths."
      },
      "Alcohol|Caffeine": {
        level: "caution",
        summary: "Caffeine masks alcohol's sedative effects, encouraging riskier drinking.",
        detail: "Feeling 'wide awake drunk' leads people to drink more and take more risks, but coordination and judgment are just as impaired. This combination is linked to binge drinking and injuries."
      },
      "Alcohol|Cocaine": {
        level: "unsafe",
        summary: "The liver combines them into cocaethylene, a toxic metabolite that stresses the heart and liver.",
        detail: "Cocaethylene is more cardiotoxic and lasts longer than cocaine itself, raising the risk of heart attack, stroke, and liver damage well beyond either drug alone. Alcohol also masks how much cocaine you've taken."
      },
      "Alcohol|Cough Medicine (DXM)": {
        level: "deadly",
        summary: "Both depress the central nervous system, heavily amplifying sedation and impairment.",
        detail: "This combination raises the risk of respiratory depression, blackouts, severe vomiting, and choking on vomit while sedated. High doses of either make it far worse."
      },
      "Alcohol|Ketamine": {
        level: "deadly",
        summary: "Together they can cause heavy sedation, unconsciousness, and respiratory depression.",
        detail: "Ketamine plus alcohol dramatically raises the risk of passing out and vomiting while unconscious (aspiration). Many ketamine-related deaths involve alcohol. Even moderate amounts of both are dangerous."
      },
      "Alcohol|LSD": {
        level: "caution",
        summary: "Alcohol dulls parts of an LSD trip but makes behavior more unpredictable.",
        detail: "The mix can cause nausea, blackout behavior, and panic during the trip. Drinking to 'take the edge off' tends to add impairment without genuinely calming the experience."
      },
      "Alcohol|MAOI": {
        level: "deadly",
        summary: "Alcohol with MAOIs can trigger dangerous blood pressure spikes and heavy sedation.",
        detail: "Tyramine-rich drinks such as red wine and tap beer can cause a hypertensive crisis in people taking MAOIs, and alcohol's sedative effects are amplified. People on MAOIs are advised to avoid alcohol entirely."
      },
      "Alcohol|MDMA": {
        level: "unsafe",
        summary: "Alcohol worsens dehydration and masks MDMA's warning signs.",
        detail: "Both interfere with body-temperature regulation and fluid balance, raising the risk of heat stroke and cardiovascular stress. Alcohol also blunts the high, tempting people to redose MDMA."
      },
      "Alcohol|Marijuana": {
        level: "caution",
        summary: "Being 'crossfaded' commonly causes dizziness, nausea, and strongly impaired judgment.",
        detail: "Alcohol increases THC absorption, which can lead to 'greening out' - spins, vomiting, anxiety, and paranoia. The order matters little; impairment stacks either way."
      },
      "Alcohol|Mushrooms": {
        level: "caution",
        summary: "Alcohol can worsen nausea and confusion during a mushroom trip.",
        detail: "Drinking may blunt the trip at first, then lead to delayed, unpredictable intoxication with more nausea, dizziness, and poor decision-making."
      },
      "Alcohol|Opioids": {
        level: "deadly",
        summary: "Both slow breathing and heart rate to dangerous levels.",
        detail: "Alcohol is involved in a large share of opioid overdose deaths because the respiratory depression compounds. Even prescription opioid doses become dangerous with drinking."
      },
      "Alcohol|SSRI": {
        level: "unsafe",
        summary: "Alcohol adds sedation, worsens SSRI side effects, and undermines the medication's purpose.",
        detail: "Some SSRIs heighten sensitivity to alcohol, increasing drowsiness, dizziness, and blackout risk. Alcohol is also a depressant, working directly against the condition SSRIs treat."
      },
      "Alcohol|Tylenol/Acetaminophen": {
        level: "unsafe",
        summary: "Both are processed by the liver; together they raise the risk of serious liver damage.",
        detail: "The danger is highest with heavy or chronic drinking, or with acetaminophen doses above the daily limit. An occasional normal dose in a light drinker is lower risk, but the safest choice is not to combine them."
      },

      // ---- Aspirin/Ibuprofen (13 pairs) ----------------------------------------
      "Aspirin/Ibuprofen|Benzos": {
        level: "low",
        summary: "No major interaction between NSAIDs and benzodiazepines.",
        detail: "Benzodiazepine drowsiness is unaffected by NSAIDs. Use each as directed."
      },
      "Aspirin/Ibuprofen|Caffeine": {
        level: "low",
        summary: "No significant interaction - they're combined in some over-the-counter pain relievers.",
        detail: "Caffeine can even enhance pain relief slightly, which is why some headache formulas include it. Follow normal dosing for each."
      },
      "Aspirin/Ibuprofen|Cocaine": {
        level: "low",
        summary: "No major direct interaction, though NSAIDs do nothing to blunt cocaine's risks.",
        detail: "Chronic use of both stresses the kidneys and cardiovascular system, but a normal NSAID dose doesn't meaningfully interact with cocaine."
      },
      "Aspirin/Ibuprofen|Cough Medicine (DXM)": {
        level: "low",
        summary: "Minimal interaction between NSAIDs and DXM at normal doses.",
        detail: "Check labels on combination cold products - many already contain a pain reliever, so avoid accidentally doubling ingredients."
      },
      "Aspirin/Ibuprofen|Ketamine": {
        level: "low",
        summary: "No significant interaction at normal doses.",
        detail: "Heavy chronic ketamine use stresses the bladder and kidneys, and long-term NSAID use also affects the kidneys, but occasional combined use poses little added risk."
      },
      "Aspirin/Ibuprofen|LSD": {
        level: "low",
        summary: "No known significant interaction.",
        detail: "NSAIDs neither strengthen nor weaken LSD's effects."
      },
      "Aspirin/Ibuprofen|MAOI": {
        level: "low",
        summary: "Generally safe at recommended doses.",
        detail: "Plain NSAIDs don't trigger the tyramine or serotonin problems associated with MAOIs. Avoid combination cold products, which may contain ingredients that do interact."
      },
      "Aspirin/Ibuprofen|MDMA": {
        level: "low",
        summary: "No major direct interaction.",
        detail: "Be sensible about hydration: NSAIDs can slightly worsen the low-sodium state (hyponatremia) that can occur when overhydrating on MDMA. Sip, don't chug."
      },
      "Aspirin/Ibuprofen|Marijuana": {
        level: "low",
        summary: "No significant interaction.",
        detail: "These are commonly used together without issue at normal doses."
      },
      "Aspirin/Ibuprofen|Mushrooms": {
        level: "low",
        summary: "No known significant interaction.",
        detail: "NSAIDs don't meaningfully change a mushroom trip."
      },
      "Aspirin/Ibuprofen|Opioids": {
        level: "low",
        summary: "Often prescribed together for pain relief.",
        detail: "They relieve pain through different pathways, which is why this pairing is common in medicine. Follow prescribed dosing."
      },
      "Aspirin/Ibuprofen|SSRI": {
        level: "caution",
        summary: "SSRIs and NSAIDs each raise bleeding risk; together the risk of stomach bleeding is notably higher.",
        detail: "Occasional NSAID use is fine for most people on SSRIs, but regular combined use raises gastrointestinal bleeding risk - worth discussing with a doctor if you need both often."
      },
      "Aspirin/Ibuprofen|Tylenol/Acetaminophen": {
        level: "low",
        summary: "Generally safe together when each is used properly.",
        detail: "They work via different pathways and are often alternated or combined for stronger pain relief. Respect the daily maximum of each."
      },

      // ---- Benzos (12 pairs) ----------------------------------------------------
      "Benzos|Caffeine": {
        level: "low",
        summary: "Caffeine mildly counteracts benzodiazepine sedation; no dangerous interaction.",
        detail: "The two simply push in opposite directions. Heavy caffeine use can undermine an anti-anxiety benzo's purpose, but the combination isn't hazardous."
      },
      "Benzos|Cocaine": {
        level: "unsafe",
        summary: "Cocaine masks benzodiazepine sedation, hiding how impaired you actually are.",
        detail: "The opposing effects invite redosing of both. When shorter-acting cocaine wears off, the remaining benzodiazepine load can cause blackouts or heavy over-sedation."
      },
      "Benzos|Cough Medicine (DXM)": {
        level: "caution",
        summary: "Both cause sedation and impaired coordination at recreational doses.",
        detail: "Expect amplified drowsiness, dizziness, and memory gaps. Benzos also blunt DXM's dissociative effects, which can tempt dangerous redosing."
      },
      "Benzos|Ketamine": {
        level: "unsafe",
        summary: "Combined heavy sedation with blackouts, memory loss, and injury risk.",
        detail: "Both impair coordination and consciousness. Together they raise the risk of falls, vomiting while sedated, and being unable to respond to danger. Benzos also blunt ketamine's effects, inviting redosing."
      },
      "Benzos|LSD": {
        level: "low",
        summary: "Benzos blunt or end LSD trips - they're the standard 'trip killer.'",
        detail: "This combination is generally low risk; benzodiazepines are what medical staff actually use to calm a difficult trip. The main downside is heavy sedation afterward."
      },
      "Benzos|MAOI": {
        level: "caution",
        summary: "Additive sedation is the main concern; no severe direct interaction.",
        detail: "MAOIs can enhance benzodiazepine drowsiness and grogginess. The combination is sometimes used medically but warrants lower doses and care."
      },
      "Benzos|MDMA": {
        level: "caution",
        summary: "Benzos dull MDMA's stimulant effects and add sedation.",
        detail: "Some people use a benzo to ease the comedown, which is relatively low risk - but taking them together mid-session invites redosing MDMA and adds blackout risk."
      },
      "Benzos|Marijuana": {
        level: "caution",
        summary: "Strongly amplified drowsiness, confusion, and impaired memory.",
        detail: "Both impair coordination and short-term memory, raising accident risk. Avoid driving or anything demanding while combining them."
      },
      "Benzos|Mushrooms": {
        level: "low",
        summary: "Benzos calm or end mushroom trips, much like with LSD.",
        detail: "Generally low risk - benzodiazepines are the standard way to abort an overwhelming psychedelic experience. Expect strong sedation afterward."
      },
      "Benzos|Opioids": {
        level: "deadly",
        summary: "Both suppress breathing; together they are a leading cause of overdose deaths.",
        detail: "Opioids combined with benzodiazepines greatly enhance respiratory depression and sedation. A large share of opioid overdose deaths also involve a benzo. Do not mix."
      },
      "Benzos|SSRI": {
        level: "caution",
        summary: "Commonly co-prescribed, but expect added drowsiness - and some SSRIs raise benzo levels.",
        detail: "Certain SSRIs (notably fluvoxamine) slow benzodiazepine breakdown, strengthening sedation. Watch for excessive drowsiness, memory issues, and confusion, especially when starting either drug."
      },
      "Benzos|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No major interaction at recommended doses.",
        detail: "Acetaminophen doesn't change benzodiazepine effects. Just respect the daily acetaminophen limit."
      },

      // ---- Caffeine (11 pairs) --------------------------------------------------
      "Caffeine|Cocaine": {
        level: "caution",
        summary: "Two stimulants add cardiovascular strain - faster heart rate and higher blood pressure.",
        detail: "Caffeine compounds cocaine's stress on the heart and can worsen anxiety and jitteriness. Risk grows with dose and with any heart condition."
      },
      "Caffeine|Cough Medicine (DXM)": {
        level: "low",
        summary: "Mild interaction; mainly extra jitteriness at higher doses.",
        detail: "Large amounts of both can raise heart rate and restlessness, but normal use poses little risk."
      },
      "Caffeine|Ketamine": {
        level: "low",
        summary: "No significant interaction.",
        detail: "Caffeine may slightly counteract ketamine's sedation but the combination isn't hazardous at normal doses."
      },
      "Caffeine|LSD": {
        level: "low",
        summary: "No dangerous interaction, but caffeine can add restlessness to a trip.",
        detail: "Extra stimulation can nudge an LSD experience toward anxiety or jitteriness. Moderate intake is the sensible move."
      },
      "Caffeine|MAOI": {
        level: "caution",
        summary: "MAOIs slow caffeine breakdown, making its effects stronger and longer.",
        detail: "Expect amplified jitteriness, palpitations, and insomnia from normal caffeine amounts. People on MAOIs are usually advised to keep caffeine intake low."
      },
      "Caffeine|MDMA": {
        level: "caution",
        summary: "Additive heart-rate, blood-pressure, and dehydration effects.",
        detail: "Caffeine (including energy drinks) adds cardiovascular load and worsens dehydration and overheating risk on MDMA. Common in party settings, but worth actively limiting."
      },
      "Caffeine|Marijuana": {
        level: "low",
        summary: "No significant interaction.",
        detail: "A very common combination. Effects mostly just coexist - caffeine's alertness and cannabis's relaxation."
      },
      "Caffeine|Mushrooms": {
        level: "low",
        summary: "No dangerous interaction; caffeine may add restlessness early in a trip.",
        detail: "Some people drink caffeinated tea with mushrooms without issue. High caffeine doses can push a trip toward anxiety."
      },
      "Caffeine|Opioids": {
        level: "low",
        summary: "No major interaction.",
        detail: "Caffeine mildly counteracts opioid drowsiness but doesn't protect against overdose in any way."
      },
      "Caffeine|SSRI": {
        level: "low",
        summary: "Generally safe; one SSRI (fluvoxamine) makes caffeine last much longer.",
        detail: "Fluvoxamine strongly slows caffeine clearance, so normal coffee intake can feel excessive - jitters and insomnia. Other SSRIs interact minimally."
      },
      "Caffeine|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No significant interaction - they're combined in some OTC medicines.",
        detail: "Caffeine appears alongside acetaminophen in several headache formulas. Follow normal dosing."
      },

      // ---- Cocaine (10 pairs) ---------------------------------------------------
      "Cocaine|Cough Medicine (DXM)": {
        level: "caution",
        summary: "Opposing stimulant and dissociative effects with unpredictable cardiovascular strain.",
        detail: "Both can raise heart rate; the mismatch of effects impairs judgment and can produce a confusing, uncomfortable state."
      },
      "Cocaine|Ketamine": {
        level: "unsafe",
        summary: "Cocaine masks ketamine's sedation while forcing the heart to work harder.",
        detail: "The stimulant/dissociative mismatch invites redosing and impairs coordination badly. When cocaine's short effect fades, heavy ketamine sedation can surface suddenly."
      },
      "Cocaine|LSD": {
        level: "caution",
        summary: "Cocaine tends to inject anxiety and paranoia into a trip.",
        detail: "Its short duration is the trap: the crash arrives mid-trip and can flip the experience into panic. Cardiovascular stimulation also stacks with LSD's."
      },
      "Cocaine|MAOI": {
        level: "deadly",
        summary: "Risk of hypertensive crisis - a dangerous blood pressure spike.",
        detail: "MAOIs block the breakdown of stimulant neurotransmitters, so cocaine can push blood pressure to stroke or heart-attack levels. This combination is contraindicated."
      },
      "Cocaine|MDMA": {
        level: "unsafe",
        summary: "Both are strong stimulants that raise heart rate, blood pressure, and body temperature.",
        detail: "The combined cardiovascular load and overheating risk are substantially higher than either alone. Cocaine also blunts some of MDMA's desired effects, inviting redosing."
      },
      "Cocaine|Marijuana": {
        level: "caution",
        summary: "Cannabis can amplify cocaine's anxiety, paranoia, and racing heart.",
        detail: "Both raise heart rate, and the combination can produce dizziness, nausea, or panic - especially in people prone to anxiety."
      },
      "Cocaine|Mushrooms": {
        level: "caution",
        summary: "Cocaine's stimulation and crash can destabilize a mushroom trip.",
        detail: "Elevated heart rate plus a mid-trip comedown makes the experience unpredictable and anxiety-prone."
      },
      "Cocaine|Opioids": {
        level: "deadly",
        summary: "The classic 'speedball' - each drug hides the other's overdose warning signs.",
        detail: "Cocaine masks opioid sedation while opioids mask overstimulation. Because cocaine wears off sooner, respiratory depression can surge suddenly. This combination has caused many well-documented deaths."
      },
      "Cocaine|SSRI": {
        level: "unsafe",
        summary: "Raises serotonin syndrome risk and produces harsher comedowns.",
        detail: "Cocaine affects serotonin alongside dopamine; with an SSRI the load is higher. Users also commonly report blunted effects and worse mood crashes."
      },
      "Cocaine|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No major direct interaction.",
        detail: "Heavy cocaine use stresses the liver, which also processes acetaminophen - a concern for chronic use, not occasional normal doses."
      },

      // ---- Cough Medicine (DXM) (9 pairs) ---------------------------------------
      "Cough Medicine (DXM)|Ketamine": {
        level: "caution",
        summary: "Two dissociatives - expect severely amplified dissociation and loss of coordination.",
        detail: "The combination can produce overwhelming detachment, nausea, and inability to move safely. Effects stack unpredictably; keep doses low if combining at all."
      },
      "Cough Medicine (DXM)|LSD": {
        level: "caution",
        summary: "DXM can intensify and distort an LSD trip unpredictably.",
        detail: "The dissociative-plus-psychedelic combination is disorienting and can become overwhelming, with amplified confusion and nausea."
      },
      "Cough Medicine (DXM)|MAOI": {
        level: "deadly",
        summary: "DXM with MAOIs can trigger life-threatening serotonin syndrome.",
        detail: "DXM is strongly serotonergic. Combined with an MAOI, it can cause severe serotonin syndrome - high fever, rigidity, seizures. This combination is contraindicated; avoid DXM entirely while on MAOIs."
      },
      "Cough Medicine (DXM)|MDMA": {
        level: "deadly",
        summary: "Both flood the serotonin system - high risk of serotonin syndrome and severe overheating.",
        detail: "DXM also blocks the sweating response MDMA relies on to shed heat, compounding hyperthermia risk. This is a known dangerous combination; do not mix."
      },
      "Cough Medicine (DXM)|Marijuana": {
        level: "caution",
        summary: "Cannabis intensifies DXM's dissociation, dizziness, and nausea.",
        detail: "The combination can become far more disorienting than expected, with strong couch-lock, confusion, and vomiting at higher DXM doses."
      },
      "Cough Medicine (DXM)|Mushrooms": {
        level: "caution",
        summary: "Dissociative plus psychedelic effects stack unpredictably.",
        detail: "Expect intensified, harder-to-navigate experiences with more confusion and nausea than either alone."
      },
      "Cough Medicine (DXM)|Opioids": {
        level: "deadly",
        summary: "Additive respiratory depression, plus serotonin risk with certain opioids.",
        detail: "Both depress breathing at high doses, and opioids like tramadol or pethidine add serotonin syndrome risk on top. Avoid this combination."
      },
      "Cough Medicine (DXM)|SSRI": {
        level: "unsafe",
        summary: "Meaningful risk of serotonin syndrome.",
        detail: "Both raise serotonin activity. People on SSRIs should avoid recreational DXM and check with a doctor or pharmacist even for cough-suppressant doses."
      },
      "Cough Medicine (DXM)|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No interaction between DXM and acetaminophen themselves.",
        detail: "The real hazard is accidental double-dosing: many cough/cold products already contain acetaminophen. Check every label and respect the daily limit."
      },

      // ---- Ketamine (8 pairs) ---------------------------------------------------
      "Ketamine|LSD": {
        level: "caution",
        summary: "Strong synergy - intense dissociation layered onto a psychedelic trip.",
        detail: "The combination can cause deep confusion, memory gaps, and out-of-body states. The biggest practical danger is physical: injuries from moving around while heavily dissociated."
      },
      "Ketamine|MAOI": {
        level: "unsafe",
        summary: "Poorly studied combination with blood pressure and interaction concerns - avoid.",
        detail: "Ketamine affects monoamine systems and raises blood pressure; MAOIs amplify such effects unpredictably. With little safety data, this combination is best avoided entirely."
      },
      "Ketamine|MDMA": {
        level: "caution",
        summary: "Energizing and dissociative effects clash, badly impairing coordination.",
        detail: "The combination increases injury risk and adds ketamine's disorientation to MDMA's cardiovascular load. If people combine them, it's typically at low doses late in a session - still warrants real caution."
      },
      "Ketamine|Marijuana": {
        level: "caution",
        summary: "Cannabis intensifies ketamine's dissociation and nausea.",
        detail: "Expect stronger, longer disorientation and more vomiting risk. Coordination is severely impaired; stay seated and safe."
      },
      "Ketamine|Mushrooms": {
        level: "caution",
        summary: "Severe disorientation and a strong sense of detachment.",
        detail: "The dissociative-plus-psychedelic mix can be overwhelming and disabling. Loss of coordination and confusion make a safe setting essential."
      },
      "Ketamine|Opioids": {
        level: "deadly",
        summary: "Combined sedation can dangerously depress breathing.",
        detail: "Both depress the central nervous system; together they raise the risk of unconsciousness, vomiting while sedated, and fatal respiratory depression."
      },
      "Ketamine|SSRI": {
        level: "low",
        summary: "No major interaction at typical doses; SSRIs may slightly blunt ketamine.",
        detail: "Ketamine-based depression treatments are routinely given to people already on SSRIs under medical supervision. Recreationally, expect possibly weakened ketamine effects."
      },
      "Ketamine|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No significant interaction.",
        detail: "Acetaminophen doesn't meaningfully change ketamine's effects at normal doses."
      },

      // ---- LSD (7 pairs) ----------------------------------------------------------
      "LSD|MAOI": {
        level: "unsafe",
        summary: "MAOIs change how psychedelics behave - unpredictably blunting or intensifying them.",
        detail: "Reports range from a muted trip to unexpectedly strong, erratic effects. With unpredictable outcomes and little safety data, harm-reduction guidance is to avoid the combination."
      },
      "LSD|MDMA": {
        level: "caution",
        summary: "'Candy flipping' strongly intensifies both drugs.",
        detail: "The combination can be euphoric or overwhelming depending on dose and setting. It adds MDMA's cardiovascular and overheating load to a long psychedelic trip - dose conservatively if at all."
      },
      "LSD|Marijuana": {
        level: "caution",
        summary: "Cannabis can dramatically intensify an LSD trip, often unexpectedly.",
        detail: "Even a small amount mid-trip can bring back visuals and anxiety at full strength, and is a common trigger for paranoia or a difficult trip."
      },
      "LSD|Mushrooms": {
        level: "caution",
        summary: "Two psychedelics stack into an unpredictable, intense experience.",
        detail: "Effects don't simply add - they compound. Strong visual distortion, ego dissolution, and emotional swings become much more likely."
      },
      "LSD|Opioids": {
        level: "caution",
        summary: "No strong direct interaction, but sedation plus a trip is a risky mix.",
        detail: "Opioid drowsiness and impaired judgment during a psychedelic experience raise the chance of accidents and poor decisions. The opioid's own overdose risks remain unchanged."
      },
      "LSD|SSRI": {
        level: "caution",
        summary: "SSRIs usually blunt LSD's effects noticeably.",
        detail: "The serotonin-syndrome risk from this pair is low, but people often take more LSD to compensate for the blunting - a bad idea that leads to unpredictable, extended trips."
      },
      "LSD|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No known significant interaction.",
        detail: "Acetaminophen doesn't change LSD's effects."
      },

      // ---- MAOI (6 pairs) ---------------------------------------------------------
      "MAOI|MDMA": {
        level: "deadly",
        summary: "One of the most dangerous drug combinations - severe serotonin syndrome.",
        detail: "MAOIs block the breakdown of the serotonin flood MDMA causes, which can produce seizures, extreme hyperthermia, and death. Never combine these, and respect the multi-week washout period after stopping an MAOI."
      },
      "MAOI|Marijuana": {
        level: "unsafe",
        summary: "MAOIs can unpredictably amplify THC's effects.",
        detail: "Altered neurotransmitter processing may cause unexpectedly strong highs, racing heart, or extreme drowsiness. Data is limited, which itself is a reason for caution."
      },
      "MAOI|Mushrooms": {
        level: "unsafe",
        summary: "MAOIs strongly potentiate and prolong psilocybin, with unpredictable intensity.",
        detail: "This mirrors how ayahuasca combinations work - the trip can become far stronger and longer than intended. On prescription MAOIs the outcome is unpredictable; avoid."
      },
      "MAOI|Opioids": {
        level: "deadly",
        summary: "Can cause fatal reactions - serotonin syndrome or severe respiratory depression.",
        detail: "Certain opioids (tramadol, meperidine/pethidine, methadone) can trigger serotonin syndrome with MAOIs, and MAOIs can also dangerously potentiate other opioids. This combination is medically contraindicated."
      },
      "MAOI|SSRI": {
        level: "deadly",
        summary: "Together they cause severe serotonin syndrome - seizures, hyperthermia, death.",
        detail: "These two antidepressant classes must never overlap. Switching between them requires a doctor-supervised washout period (typically two weeks or more; five for fluoxetine)."
      },
      "MAOI|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No significant interaction at normal doses.",
        detail: "Acetaminophen is one of the safer pain relievers for people on MAOIs. Avoid combination cold products, which may hide interacting ingredients like DXM."
      },

      // ---- MDMA (5 pairs) ---------------------------------------------------------
      "MDMA|Marijuana": {
        level: "caution",
        summary: "Cannabis amplifies MDMA's high but also its anxiety and dizziness.",
        detail: "A common combination, but it can intensify paranoia, nausea, and memory issues - and smoking during the comedown can worsen the crash for some people."
      },
      "MDMA|Mushrooms": {
        level: "caution",
        summary: "'Hippie flipping' intensifies both - emotionally powerful but unpredictable.",
        detail: "Expect strong emotional swings and a much more intense experience than either alone. MDMA's cardiovascular and overheating risks still apply throughout."
      },
      "MDMA|Opioids": {
        level: "unsafe",
        summary: "Each masks the other's warning signs while stressing the body from both directions.",
        detail: "Stimulation hides opioid sedation and vice versa, inviting overdose. Tramadol is especially dangerous with MDMA - it adds seizure and serotonin syndrome risk."
      },
      "MDMA|SSRI": {
        level: "unsafe",
        summary: "SSRIs block most of MDMA's effect, and compensating by redosing is dangerous.",
        detail: "The SSRI occupies the transporter MDMA needs, so the roll barely works. Taking more to chase it raises serotonin syndrome and cardiovascular risk without delivering the desired effect."
      },
      "MDMA|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No major direct interaction.",
        detail: "Acetaminophen doesn't change MDMA's effects. Both pass through the liver, so keep acetaminophen within normal dosing."
      },

      // ---- Marijuana (4 pairs) ------------------------------------------------------
      "Marijuana|Mushrooms": {
        level: "caution",
        summary: "Cannabis amplifies mushroom visuals and intensity - a common trigger for anxiety.",
        detail: "Smoking during a trip can sharply intensify it, which experienced users sometimes want but which frequently tips inexperienced users into paranoia or panic."
      },
      "Marijuana|Opioids": {
        level: "caution",
        summary: "Additive sedation, dizziness, and impaired coordination.",
        detail: "Cannabis deepens opioid drowsiness and cognitive impairment. It doesn't meaningfully worsen respiratory depression on its own, but the combined impairment raises accident risk."
      },
      "Marijuana|SSRI": {
        level: "low",
        summary: "Generally low risk; mild added drowsiness or dizziness is possible.",
        detail: "No major interaction is documented for most people. Heavy cannabis use can work against depression treatment, and CBD-heavy products can slightly alter some medication levels."
      },
      "Marijuana|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No significant interaction.",
        detail: "Commonly used together without issue at normal doses."
      },

      // ---- Mushrooms (3 pairs) -------------------------------------------------------
      "Mushrooms|Opioids": {
        level: "caution",
        summary: "Sedation plus impaired judgment mid-trip is a risky mix.",
        detail: "There's no strong direct interaction, but opioid drowsiness during a psychedelic experience invites accidents and poor decisions, and nausea from both can stack."
      },
      "Mushrooms|SSRI": {
        level: "caution",
        summary: "SSRIs usually blunt psilocybin's effects noticeably.",
        detail: "Serotonin syndrome risk from this pair is low, but taking more mushrooms to push through the blunting leads to unpredictable, extended trips. Don't redose to compensate."
      },
      "Mushrooms|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No known significant interaction.",
        detail: "Acetaminophen doesn't change a mushroom trip."
      },

      // ---- Opioids (2 pairs) -----------------------------------------------------------
      "Opioids|SSRI": {
        level: "unsafe",
        summary: "Serotonin syndrome risk with several common opioids, plus added sedation.",
        detail: "Tramadol, fentanyl, methadone, and meperidine all have serotonergic activity that stacks with SSRIs. Watch for agitation, sweating, twitching, and fever; combined sedation also increases."
      },
      "Opioids|Tylenol/Acetaminophen": {
        level: "low",
        summary: "A standard combination in prescription painkillers.",
        detail: "Many opioid pills (like Percocet or Vicodin) already contain acetaminophen - do not add more on top, and stay under the daily acetaminophen limit to protect your liver."
      },

      // ---- SSRI (1 pair) -----------------------------------------------------------------
      "SSRI|Tylenol/Acetaminophen": {
        level: "low",
        summary: "No significant interaction.",
        detail: "Acetaminophen is generally the preferred over-the-counter pain reliever for people on SSRIs, since (unlike NSAIDs) it doesn't add bleeding risk."
      }
    };

    // Canonical key for an unordered drug pair - order of arguments never matters.
    const pairKey = (a, b) => [a, b].sort().join("|");

    const LEVEL_LABELS = {
      deadly:  "Deadly 💀",
      unsafe:  "Unsafe 😬",
      caution: "Caution ⚠️",
      low:     "Low Risk ✅",
      unknown: "Unknown ❓"
    };

    // Typed input is matched case-insensitively, plus a few common nicknames.
    const ALIASES = {
      "benzodiazepines": "Benzos",
      "xanax": "Benzos",
      "adderall": "Adderall/Ritalin",
      "ritalin": "Adderall/Ritalin",
      "aspirin": "Aspirin/Ibuprofen",
      "ibuprofen": "Aspirin/Ibuprofen",
      "tylenol": "Tylenol/Acetaminophen",
      "acetaminophen": "Tylenol/Acetaminophen",
      "dxm": "Cough Medicine (DXM)",
      "cough medicine": "Cough Medicine (DXM)",
      "weed": "Marijuana",
      "cannabis": "Marijuana",
      "shrooms": "Mushrooms",
      "acid": "LSD",
      "molly": "MDMA",
      "ecstasy": "MDMA"
    };

    const CANONICAL = {};
    DRUGS.forEach(d => { CANONICAL[d.toLowerCase()] = d; });
    Object.entries(ALIASES).forEach(([alias, name]) => { CANONICAL[alias] = name; });

    // Returns the canonical drug name for any recognized input, else null.
    function canonicalDrug(value) {
      return CANONICAL[value.trim().toLowerCase()] || null;
    }

    // Order-independent lookup; falls back to an explicit "unknown" (never a
    // false "low risk") if an entry is somehow missing.
    function getCombinationInfo(d1, d2) {
      const entry = INTERACTIONS[pairKey(d1, d2)];
      if (!entry) {
        return {
          level: "unknown",
          summary: "No data available for this combination.",
          detail: "This pair is missing from the reference data. Treat it as potentially risky and consult a medical professional."
        };
      }
      return entry;
    }

    // Data sanity check: warn about missing pairs or misspelled keys so edits
    // to the data above can't silently break coverage.
    (function checkInteractionData() {
      const missing = [];
      for (let i = 0; i < DRUGS.length; i++) {
        for (let j = i + 1; j < DRUGS.length; j++) {
          const key = pairKey(DRUGS[i], DRUGS[j]);
          if (!INTERACTIONS[key]) missing.push(key);
        }
      }
      if (missing.length) console.warn("Missing interaction entries:", missing);

      Object.keys(INTERACTIONS).forEach(key => {
        const parts = key.split("|");
        if (parts.length !== 2 || !DRUGS.includes(parts[0]) || !DRUGS.includes(parts[1]) || pairKey(parts[0], parts[1]) !== key) {
          console.warn("Bad interaction key (typo or wrong order):", key);
        }
      });
    })();

    const drug1Input = document.getElementById("drug1Input");
    const drug2Input = document.getElementById("drug2Input");
    const drug1Display = document.getElementById("drug1Display");
    const drug2Display = document.getElementById("drug2Display");
    const mixButton = document.getElementById("mixButton");
    const wordBankButtons = document.querySelectorAll(".word-bank button");
    const resultModal = document.getElementById("resultModal");
    const modalContent = document.getElementById("modalContent");
    const resultTitle = document.getElementById("resultTitle");
    const resultDescription = document.getElementById("resultDescription");
    const closeModal = document.getElementById("closeModal");
    const learnMoreButton = document.getElementById("learnMoreButton");
    const moreInfoDiv = document.getElementById("moreInfo");
    const effectOverlay = document.getElementById("effectOverlay");

    function updateDisplay() {
      const c1 = canonicalDrug(drug1Input.value);
      const c2 = canonicalDrug(drug2Input.value);
      drug1Display.textContent = c1 || drug1Input.value.trim() || "_____";
      drug2Display.textContent = c2 || drug2Input.value.trim() || "_____";
      mixButton.disabled = !(c1 && c2 && c1 !== c2);
      mixButton.classList.toggle("enabled", !mixButton.disabled);
      wordBankButtons.forEach(button => {
        const drug = button.getAttribute("data-drug");
        button.classList.toggle("active", drug === c1 || drug === c2);
      });
    }

    wordBankButtons.forEach(button => {
      button.addEventListener("click", () => {
        const drug = button.getAttribute("data-drug");
        const c1 = canonicalDrug(drug1Input.value);
        const c2 = canonicalDrug(drug2Input.value);
        if (c1 === drug || c2 === drug) {
          if (c1 === drug) drug1Input.value = "";
          if (c2 === drug) drug2Input.value = "";
        } else if (!c1) {
          drug1Input.value = drug;
        } else {
          drug2Input.value = drug;
        }
        updateDisplay();
      });
    });

    drug1Input.addEventListener("input", updateDisplay);
    drug2Input.addEventListener("input", updateDisplay);

    function playEffect(level) {
      effectOverlay.innerHTML = "";
      const popupWidth = modalContent.offsetWidth;
      const popupHeight = modalContent.offsetHeight;
      const corners = [
        { left: 0, top: 0 },
        { left: popupWidth, top: 0 },
        { left: 0, top: popupHeight },
        { left: popupWidth, top: popupHeight }
      ];
      const emojis = level === "deadly"
        ? ["💀", "☠️", "😵"]
        : ["⭐", "🎊", "✨", "🍀"];
      corners.forEach(corner => {
        for (let j = 0; j < 3; j++) {
          const span = document.createElement("span");
          span.className = "effect-item";
          span.textContent = emojis[Math.floor(Math.random() * emojis.length)];
          span.style.left = corner.left + "px";
          span.style.top = corner.top + "px";
          const isLeft = (corner.left === 0);
          const isTop = (corner.top === 0);
          const dx = isLeft ? (100 + Math.random() * 150) : (-100 - Math.random() * 150);
          const dy = isTop ? (-80 + Math.random() * 30) : (-40 + Math.random() * 20);
          const dx2 = isLeft ? (60 + Math.random() * 100) : (-60 - Math.random() * 100);
          span.style.setProperty("--dx", dx + "px");
          span.style.setProperty("--dy", dy + "px");
          span.style.setProperty("--dx2", dx2 + "px");
          span.addEventListener("animationend", () => { span.remove(); });
          effectOverlay.appendChild(span);
        }
      });
      effectOverlay.style.display = "block";
    }

    function openModal(info) {
      modalContent.classList.remove("level-deadly", "level-unsafe", "level-caution", "level-low", "level-unknown");
      modalContent.classList.add("level-" + info.level);
      resultTitle.textContent = LEVEL_LABELS[info.level] || LEVEL_LABELS.unknown;
      resultDescription.textContent = info.summary;
      moreInfoDiv.textContent = info.detail;
      moreInfoDiv.style.display = "none";
      learnMoreButton.textContent = "Learn More";
      resultModal.classList.add("open");
      closeModal.focus();

      if (info.level === "deadly" || info.level === "low") {
        playEffect(info.level);
      } else {
        effectOverlay.style.display = "none";
      }
    }

    function hideModal() {
      resultModal.classList.remove("open");
      effectOverlay.style.display = "none";
      effectOverlay.innerHTML = "";
      mixButton.focus();
    }

    mixButton.addEventListener("click", () => {
      const d1 = canonicalDrug(drug1Input.value);
      const d2 = canonicalDrug(drug2Input.value);
      if (!d1 || !d2 || d1 === d2) return;
      openModal(getCombinationInfo(d1, d2));
    });

    closeModal.addEventListener("click", hideModal);
    window.addEventListener("click", (e) => {
      if (e.target === resultModal) hideModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && resultModal.classList.contains("open")) hideModal();
    });

    learnMoreButton.addEventListener("click", () => {
      const hidden = moreInfoDiv.style.display === "none";
      moreInfoDiv.style.display = hidden ? "block" : "none";
      learnMoreButton.textContent = hidden ? "Show Less" : "Learn More";
    });

    updateDisplay();
  </script>
</body>
</html>
'''


@app.route("/")
def index():
    return html


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
