
(function () {
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;

  var assistantOn      = false;   // becomes true after the first tap, stays true
  var assistantMuted   = false;   // true while paused (tap again, or say "stop listening")
  // true while another feature (currently: Object Finder) needs sole use of
  // the microphone. Separate from assistantMuted so we never accidentally
  // un-mute someone who muted the assistant on purpose before opening Finder.
  var assistantSuspended = false;
  var assistantRec     = null;
  var restartTimer      = null;
  var lastAssistantReply = "";

  function assistantLangCode() {
    return currentLang === "hi" ? "hi-IN" : currentLang === "mr" ? "mr-IN" : "en-IN";
  }

  function setStatus(text) {
    // Status bubble removed — no visible text is shown when the mic is tapped.
  }

  function setFabState(state) {
    // state: "off" | "listening" | "muted"
    var fab = document.getElementById("assistant-fab");
    if (!fab) return;
    fab.classList.toggle("active",    state !== "off");
    fab.classList.toggle("listening", state === "listening");
    fab.classList.toggle("muted",     state === "muted");
  }

  // Localized strings the assistant itself needs to speak/show, in the
  // app's 3 supported languages (kept separate from the LANGS table above
  // since these are assistant-only phrases, not on-screen UI text).
  var ASSISTANT_STRINGS = {
    en: {
      welcome:   "Voice assistant on. I'm listening. You can say things like, go to navigation and search for a place, or start currency recognition.",
      listening: "Listening…",
      muted:     "Voice assistant paused. Tap the mic to resume.",
      notUnderstood: "Sorry, I didn't catch a command there. Say \"what can I say\" to hear examples.",
      notSupported: "Voice commands aren't supported in this browser. Please use touch instead.",
      nothingToRepeat: "I haven't said anything yet.",
      notNavigating: "You're not currently navigating anywhere.",
      help: "You can say: go home. open navigation and search for a place — or, once you're on the Navigate screen, just say the place name. start currency recognition. identify the color. read text. detect objects. find my phone, or another object. open history. open settings. turn on or turn off voice alerts. speak slower, faster, or normal speed. switch to hindi, marathi, or english. repeat. stop listening.",
      searching: "Opening navigation and searching for ",
      openedHome:       "Home opened.",
      openedNavigation: "Navigation opened. Say a place name to search.",
      openedHistory:    "History opened.",
      openedSettings:   "Settings opened.",
      openedHelp:       "Help opened.",
      openedSos:        "Emergency screen opened.",
      openedLanguage:   "Language settings opened."
    },
    hi: {
      welcome:   "वॉइस असिस्टेंट चालू है। मैं सुन रहा हूँ। आप कह सकते हैं, जैसे नेविगेशन खोलो और जगह खोजो, या करेंसी पहचान शुरू करो।",
      listening: "सुन रहा हूँ…",
      muted:     "वॉइस असिस्टेंट रुका हुआ है। फिर शुरू करने के लिए माइक दबाएँ।",
      notUnderstood: "माफ़ कीजिए, मैं समझ नहीं पाया। उदाहरण सुनने के लिए कहें \"मैं क्या कह सकता हूँ\"।",
      notSupported: "इस ब्राउज़र में वॉइस कमांड काम नहीं करता। कृपया टच का उपयोग करें।",
      nothingToRepeat: "मैंने अभी तक कुछ नहीं कहा है।",
      notNavigating: "आप अभी कहीं नेविगेट नहीं कर रहे हैं।",
      help: "आप कह सकते हैं: होम जाओ। नेविगेशन खोलो और जगह खोजो — या नेविगेशन स्क्रीन पर पहुँचने के बाद बस जगह का नाम बोलो। करेंसी पहचान शुरू करो। टेक्स्ट पढ़ो। वस्तु पहचानो। मेरा फोन ढूंढो, या कोई और वस्तु। इतिहास खोलो। सेटिंग्स खोलो। आवाज़ अलर्ट चालू या बंद करो। धीरे, तेज़, या सामान्य गति में बोलो। हिंदी, मराठी या अंग्रेजी में बदलो। दोहराओ। सुनना बंद करो।",
      searching: "नेविगेशन खोल रहा हूँ और खोज रहा हूँ ",
      openedHome:       "होम खुल गया।",
      openedNavigation: "नेविगेशन खुल गया। जगह खोजने के लिए नाम बोलें।",
      openedHistory:    "इतिहास खुल गया।",
      openedSettings:   "सेटिंग्स खुल गईं।",
      openedHelp:       "मदद खुल गई।",
      openedSos:        "आपातकालीन स्क्रीन खुल गई।",
      openedLanguage:   "भाषा सेटिंग्स खुल गईं।"
    },
    mr: {
      welcome:   "व्हॉइस असिस्टंट सुरू आहे. मी ऐकत आहे. तुम्ही म्हणू शकता, जसे की नेव्हिगेशन उघडा आणि ठिकाण शोधा, किंवा चलन ओळख सुरू करा.",
      listening: "ऐकत आहे…",
      muted:     "व्हॉइस असिस्टंट थांबले आहे. पुन्हा सुरू करण्यासाठी माइक दाबा.",
      notUnderstood: "माफ करा, मला समजले नाही. उदाहरणे ऐकण्यासाठी म्हणा \"मी काय म्हणू शकतो\".",
      notSupported: "या ब्राउझरमध्ये व्हॉइस कमांड चालत नाही. कृपया टच वापरा.",
      nothingToRepeat: "मी अजून काही सांगितलेले नाही.",
      notNavigating: "तुम्ही सध्या कुठेही नेव्हिगेट करत नाही आहात.",
      help: "तुम्ही म्हणू शकता: होमवर जा. नेव्हिगेशन उघडा आणि ठिकाण शोधा — किंवा नेव्हिगेशन स्क्रीनवर पोहोचल्यावर फक्त ठिकाणाचे नाव सांगा. चलन ओळख सुरू करा. मजकूर वाचा. वस्तू ओळखा. माझा फोन शोधा, किंवा दुसरी वस्तू. इतिहास उघडा. सेटिंग्ज उघडा. आवाज अलर्ट चालू किंवा बंद करा. हळू, जलद, किंवा सामान्य वेगात बोला. हिंदी, मराठी किंवा इंग्रजीत बदला. पुन्हा सांगा. ऐकणे बंद करा.",
      searching: "नेव्हिगेशन उघडत आहे आणि शोधत आहे ",
      openedHome:       "होम उघडले.",
      openedNavigation: "नेव्हिगेशन उघडले. ठिकाण शोधण्यासाठी नाव सांगा.",
      openedHistory:    "इतिहास उघडला.",
      openedSettings:   "सेटिंग्ज उघडली.",
      openedHelp:       "मदत उघडली.",
      openedSos:        "आपत्कालीन स्क्रीन उघडली.",
      openedLanguage:   "भाषा सेटिंग्ज उघडली."
    }
  };
  function A(key) {
    var dict = ASSISTANT_STRINGS[currentLang] || ASSISTANT_STRINGS.en;
    return dict[key] !== undefined ? dict[key] : ASSISTANT_STRINGS.en[key];
  }

  function assistantSpeak(text) {
    lastAssistantReply = text;
    setStatus(text);
    // Stop listening while the assistant itself talks, so it doesn't
    // hear (and try to act on) its own voice.
    if (assistantRec) { try { assistantRec.abort(); } catch (e) {} }
    if (window.speechSynthesis) window.speechSynthesis.cancel();
    if (typeof _ttsAudioEl !== "undefined") _ttsAudioEl.pause();
    if (typeof ttsBusy !== "undefined") ttsBusy = false;
    // Shares the same generation counter as speak()/speakQueue so a late
    // response here can't play on top of newer speech, and vice versa.
    var myGen = (typeof _ttsGen !== "undefined") ? ++_ttsGen : undefined;

    var langTag = assistantLangCode();

    function speakLocallyThenRestart() {
      if (myGen !== undefined && typeof _ttsGen !== "undefined" && myGen !== _ttsGen) return;
      if (!window.speechSynthesis) { scheduleRestart(150); return; }
      var u = new SpeechSynthesisUtterance(text);
      u.lang = langTag;
      var voice = (typeof _pickVoiceFor === "function") ? _pickVoiceFor(langTag) : null;
      if (voice) u.voice = voice;
      u.rate = (typeof speechSpeed !== "undefined") ? speechSpeed : 1.0;
      // onerror still needs to resume listening, or a TTS glitch would
      // silently end hands-free mode.
      u.onend = function () { scheduleRestart(150); };
      u.onerror = function () { scheduleRestart(150); };
      window.speechSynthesis.speak(u);
    }

    if (typeof ttsBusy !== "undefined") ttsBusy = true;
    fetch((typeof apiUrl === "function" ? apiUrl("/tts") : "/tts"), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: text, lang: currentLang })
    })
    .then(function(res) {
      if (!res.ok) throw new Error('/tts returned ' + res.status);
      return res.blob();
    })
    .then(function(blob) {
      if (myGen !== undefined && typeof _ttsGen !== "undefined" && myGen !== _ttsGen) return; // superseded — drop it
      var url = URL.createObjectURL(blob);
      _ttsAudioEl.src = url;
      _ttsAudioEl.onended = function() { ttsBusy = false; URL.revokeObjectURL(url); scheduleRestart(150); };
      _ttsAudioEl.onerror = function() { ttsBusy = false; URL.revokeObjectURL(url); scheduleRestart(150); };
      return _ttsAudioEl.play();
    })
    .catch(function(err) {
      console.warn('[TTS] Server speech unavailable for assistant, falling back to local voice:', err);
      if (typeof ttsBusy !== "undefined") ttsBusy = false;
      speakLocallyThenRestart();
    });
  }

  function scheduleRestart(delay) {
    if (!assistantOn || assistantMuted || assistantSuspended) return;
    clearTimeout(restartTimer);
    restartTimer = setTimeout(startListening, delay || 300);
  }

  function startListening() {
    if (!SR || !assistantOn || assistantMuted || assistantSuspended) return;
    // Never run the mic while the app itself is mid-sentence — wait and retry.
    if (window.speechSynthesis && window.speechSynthesis.speaking) {
      scheduleRestart(300);
      return;
    }
    try {
      assistantRec = new SR();
      assistantRec.lang = assistantLangCode();
      assistantRec.interimResults = false;
      assistantRec.maxAlternatives = 1;

      assistantRec.onresult = function (e) {
        var heard = e.results[e.results.length - 1][0].transcript.trim();
        if (heard) handleAssistantCommand(heard);
      };
      assistantRec.onerror = function (e) {
        // "no-speech" / "aborted" happen constantly in normal hands-free
        // cycling (silence, or we abort it ourselves before speaking) —
        // only a real problem needs a console note.
        if (e.error !== "no-speech" && e.error !== "aborted") {
          console.warn("Assistant recognition error:", e.error);
        }
      };
      assistantRec.onend = function () {
        setFabState(assistantMuted ? "muted" : "off"); // briefly, until restart flips it back
        scheduleRestart(250);
      };

      assistantRec.start();
      setFabState("listening");
      setStatus(A("listening"));
    } catch (err) {
      scheduleRestart(500);
    }
  }

  function stopListening() {
    clearTimeout(restartTimer);
    if (assistantRec) { try { assistantRec.stop(); } catch (e) {} }
  }

  /* ---------------------------------------------------------------
     Command matching — English, Hindi (Devanagari), Marathi (Devanagari).
     Kept as small, readable regex groups rather than one giant pattern,
     so new phrases/languages are easy to add later.
  --------------------------------------------------------------- */
  function handleAssistantCommand(raw) {
    var text = raw.toLowerCase().trim();
    setStatus('"' + raw + '"');

    var m;

    // ---- repeat last thing said ----
    if (/(repeat|say (that )?again|what did you say)/.test(text) ||
        /(फिर से बोलो|दोहराओ|दुबारा बोलो)/.test(raw) ||
        /(पुन्हा सांगा|पुन्हा बोला)/.test(raw)) {
      assistantSpeak(lastAssistantReply || A("nothingToRepeat"));
      return;
    }

    // ---- list available commands ----
    if (/(what can i say|what can you do|list commands|show commands)/.test(text) ||
        /(मैं क्या कह सकता हूँ|कमांड बताओ)/.test(raw) ||
        /(मी काय म्हणू शकतो|कमांड सांगा)/.test(raw)) {
      assistantSpeak(A("help"));
      return;
    }

    // ---- pause / mute ----
    if (/(stop listening|mute (the )?assistant|pause (the )?assistant)/.test(text) ||
        /(सुनना बंद करो|असिस्टेंट बंद करो)/.test(raw) ||
        /(ऐकणे बंद करा|असिस्टंट बंद करा)/.test(raw)) {
      assistantMuted = true;
      setFabState("muted");
      assistantSpeak(A("muted"));
      return;
    }

    // ---- destination search: "go to navigation and search for X" /
    //      "navigate to X" / "take me to X" / "search for X" ----
    m = text.match(/(?:go to navigation and search for|open navigation and search for|navigate to|take me to|search for)\s+(.+)/) ||
        raw.match(/(.+?)\s*(?:को खोजो|तक जाओ|तक ले चलो|जाना है|के लिए खोजो)\s*$/) ||
        raw.match(/(.+?)\s*(?:साठी शोधा|पर्यंत जा|ला जायचे|शोधा)\s*$/);
    if (m && m[1] && m[1].trim().length > 1) {
      var dest = m[1].trim();
      go("s-navigate");
      var input = document.getElementById("search-input");
      if (input) {
        input.value = dest;
        var clear = document.getElementById("search-clear");
        if (clear) clear.style.display = "block";
      }
      setStatus(A("searching") + dest);
      if (typeof handleSearch === "function") handleSearch();
      return;
    }

    // ---- object finder: "find my X" / "where is my X" / "locate my X" ----
    m = text.match(/(?:find my|where is my|locate my|look for my)\s+(.+)/) ||
        raw.match(/मेरा\s+(.+?)\s*(?:कहाँ है|ढूंढो|ढूँढो)/) ||
        raw.match(/माझा\s+(.+?)\s*(?:कुठे आहे|शोधा)/);
    if (m && m[1] && m[1].trim().length > 0) {
      var obj = m[1].trim();
      go("s-finder");
      if (typeof parseFinderQuery === "function" && typeof setFinderTarget === "function") {
        setFinderTarget(parseFinderQuery(obj));
      }
      return;
    }

    // ---- currency recognition ----
    if (/(currency|identify (the )?note|scan (the )?currency|check currency|note recognition)/.test(text) ||
        /(करेंसी|नोट पहचानो|पैसे पहचानो|नोट.*पहचान)/.test(raw) ||
        /(चलन ओळखा|नोट ओळखा)/.test(raw)) {
      go("s-home");
      camMode("currency");
      return;
    }

    // ---- color recognition ----
    if (/(color|identify (the )?color|scan (the )?color|check color|what color)/.test(text) ||
        /(रंग|रंग पहचानो|रंग बताओ)/.test(raw) ||
        /(रंग ओळखा|रंग सांगा)/.test(raw)) {
      go("s-home");
      camMode("color");
      return;
    }

    // ---- read text / OCR ----
    if (/(read (the )?text|scan (the )?text|what does this say|read this)/.test(text) ||
        /(टेक्स्ट पढ़ो|लिखा.*पढ़ो|पढ़कर सुनाओ)/.test(raw) ||
        /(मजकूर वाचा|लिहिलेले वाचा)/.test(raw)) {
      go("s-home");
      camMode("text");
      return;
    }

    // ---- live object/hazard detection ----
    if (/(detect objects|start detection|hazard mode|live view|obstacle detection)/.test(text) ||
        /(वस्तु पहचानो|बाधा पहचानो|लाइव व्यू)/.test(raw) ||
        /(वस्तू ओळखा|अडथळे ओळखा)/.test(raw)) {
      go("s-home");
      camMode("detect");
      return;
    }

    // ---- what's around me right now (reads the current live-alert card) ----
    if (/(what.?s around|what do you see|describe surroundings|what.?s ahead)/.test(text) ||
        /(आसपास क्या है|क्या दिख रहा है)/.test(raw) ||
        /(आजूबाजूला काय आहे|काय दिसत आहे)/.test(raw)) {
      var lt = document.getElementById("live-alert-text");
      var ls = document.getElementById("live-alert-sub");
      var msg = (lt ? lt.textContent : "") + (ls && ls.textContent ? ". " + ls.textContent : "");
      assistantSpeak(msg || "Nothing detected right now.");
      return;
    }

    // ---- end / stop navigation ----
    if (/(end navigation|stop navigation|cancel navigation|stop route)/.test(text) ||
        /(नेविगेशन बंद करो|रूट बंद करो)/.test(raw) ||
        /(नेव्हिगेशन थांबवा|मार्ग थांबवा)/.test(raw)) {
      var routeScreen = document.getElementById("s-route");
      if (routeScreen && routeScreen.classList.contains("active") && typeof endRoute === "function") {
        endRoute();
      } else {
        assistantSpeak(A("notNavigating"));
      }
      return;
    }

    // ---- voice alerts / voice guidance on or off (explicit, not a blind toggle) ----
    var wantsVoiceOn  = /(turn on|enable|switch on)\s*.*(voice|alert)/.test(text) ||
                        /(आवाज़?\s*(चालू|शुरू) करो|अलर्ट चालू करो)/.test(raw) ||
                        /(आवाज (चालू|सुरू) करा|अलर्ट (चालू|सुरू) करा)/.test(raw);
    var wantsVoiceOff = /(turn off|disable|switch off|mute)\s*.*(voice|alert)/.test(text) ||
                        /(आवाज़?\s*बंद करो|अलर्ट बंद करो)/.test(raw) ||
                        /(आवाज बंद करा|अलर्ट बंद करा)/.test(raw);
    if (wantsVoiceOn || wantsVoiceOff) {
      var already = wantsVoiceOn ? voiceOn : !voiceOn;
      if (already) {
        assistantSpeak(wantsVoiceOn ? "Voice alerts are already on." : "Voice alerts are already off.");
      } else if (typeof toggleVoice === "function") {
        toggleVoice();
      }
      return;
    }
    // Bare "voice guidance" / "voice alerts" (no on/off word) still just flips it,
    // same as tapping the Settings toggle.
    if (/(voice guidance|voice alerts?)/.test(text) && typeof toggleVoice === "function") {
      toggleVoice();
      return;
    }

    // ---- speech speed ----
    function setAssistantSpeed(rate, label) {
      speechSpeed = rate;
      speedLabel  = label;
      var val = document.getElementById("speed-val");
      var sub = document.getElementById("speed-sub");
      if (val) val.textContent = label;
      if (sub) sub.textContent = label;
      assistantSpeak(V("speedSet", { label: V(label === "Slow" ? "speedSlow" : label === "Fast" ? "speedFast" : "speedNormal") }));
    }
    if (/(speak (slower|slow)|slow(er)? speed|decrease speed)/.test(text) ||
        /(धीरे बोलो|धीमी गति)/.test(raw) || /(हळू बोला|हळू वेग)/.test(raw)) {
      setAssistantSpeed(0.75, "Slow"); return;
    }
    if (/(speak (faster|fast)|fast(er)? speed|increase speed)/.test(text) ||
        /(तेज़ बोलो|तेज़ गति)/.test(raw) || /(जलद बोला|जलद वेग)/.test(raw)) {
      setAssistantSpeed(1.3, "Fast"); return;
    }
    if (/(normal speed|reset speed)/.test(text) ||
        /(सामान्य गति)/.test(raw) || /(सामान्य वेग)/.test(raw)) {
      setAssistantSpeed(1.0, "Normal"); return;
    }

    // ---- switch language (checked before generic screen names so
    //      "settings" style words don't shadow it) ----
    var wantsSwitch = /(switch to|speak|change to)/.test(text) || /(बदलो|बदला|में बदलो|मध्ये बदला)/.test(raw);
    var onLangOrSettingsScreen = ["s-language", "s-settings"].indexOf(
      (document.querySelector(".screen.active") || {}).id
    ) !== -1;
    if (wantsSwitch || onLangOrSettingsScreen || /(language)/.test(text) || /(भाषा)/.test(raw)) {
      if (/hindi/.test(text) || /हिंदी/.test(raw)) { setLang("hi"); return; }
      if (/marathi/.test(text) || /मराठी/.test(raw)) { setLang("mr"); return; }
      if (/english/.test(text) || /अंग्रेजी|इंग्रजी|इंग्लिश/.test(raw)) { setLang("en"); return; }
    }
    if (/(open language|change language|language settings)/.test(text) ||
        /(भाषा (बदलो|खोलो))/.test(raw) || /(भाषा (बदला|उघडा))/.test(raw)) {
      go("s-language"); assistantSpeak(A("openedLanguage")); return;
    }

    // ---- plain screen navigation ----
    if (/(go home|open home|home screen|go to home)/.test(text) ||
        /(होम( पर)? जाओ|घर( पर)? जाओ|मुख्य स्क्रीन)/.test(raw) ||
        /(होम(वर)? जा|मुख्यपानावर जा)/.test(raw)) {
      go("s-home"); assistantSpeak(A("openedHome")); return;
    }
    if (/(open navigation|go to navigation|where to\??$)/.test(text) ||
        /(नेविगेशन खोलो|कहाँ जाना है)/.test(raw) ||
        /(नेव्हिगेशन उघडा|कुठे जायचे)/.test(raw)) {
      go("s-navigate"); assistantSpeak(A("openedNavigation")); return;
    }
    if (/(open history|show history|go to history)/.test(text) ||
        /(इतिहास दिखाओ|इतिहास खोलो)/.test(raw) ||
        /(इतिहास दाखवा|इतिहास उघडा)/.test(raw)) {
      go("s-history"); assistantSpeak(A("openedHistory")); return;
    }
    if (/(open settings|go to settings)/.test(text) ||
        /(सेटिंग्स खोलो|सेटिंग खोलो)/.test(raw) ||
        /(सेटिंग्ज उघडा|सेटिंग उघडा)/.test(raw)) {
      go("s-settings"); assistantSpeak(A("openedSettings")); return;
    }
    if (/(open help|go to help|help screen)/.test(text) ||
        /(मदद खोलो|सहायता खोलो)/.test(raw) ||
        /(मदत उघडा|सहाय्य उघडा)/.test(raw)) {
      go("s-help"); assistantSpeak(A("openedHelp")); return;
    }
    if (/(sos|emergency)/.test(text) ||
        /(आपातकालीन|एसओएस)/.test(raw) ||
        /(आपत्कालीन)/.test(raw)) {
      go("s-sos"); assistantSpeak(A("openedSos")); return;
    }

    // ---- context-aware fallback: already on the Navigate ("Where to?")
    // screen and nothing else matched? Treat the whole utterance as a
    // destination, so the user can just say the place name without
    // having to say "search for" every time. ----
    var navScreen = document.getElementById("s-navigate");
    if (navScreen && navScreen.classList.contains("active") && raw.trim().length > 1) {
      var input2 = document.getElementById("search-input");
      if (input2) {
        input2.value = raw.trim();
        var clear2 = document.getElementById("search-clear");
        if (clear2) clear2.style.display = "block";
      }
      setStatus(A("searching") + raw.trim());
      if (typeof handleSearch === "function") handleSearch();
      return;
    }

    // ---- nothing matched ----
    assistantSpeak(A("notUnderstood"));
  }


  /* ---------------------------------------------------------------
     Tap handler for the floating button:
       1st tap ever      -> turn assistant on, speak welcome, then listen
       tap while active  -> mute / unmute
  --------------------------------------------------------------- */
  window.assistantFabTap = function () {
    if (!SR) {
      setStatus(A("notSupported"));
      if (window.speechSynthesis) {
        // Stop server audio and invalidate any in-flight /tts response first —
        // without this, a hazard/scene announcement already playing through
        // _ttsAudioEl kept playing underneath this local-voice message,
        // which is what caused two different voices to be heard at once.
        if (typeof _ttsGen !== "undefined") _ttsGen++;
        if (typeof _ttsAudioEl !== "undefined") _ttsAudioEl.pause();
        if (typeof ttsBusy !== "undefined") ttsBusy = false;
        window.speechSynthesis.cancel();
        var u = new SpeechSynthesisUtterance(A("notSupported"));
        u.lang = assistantLangCode();
        var v1 = _pickVoiceFor(assistantLangCode());
        if (v1) u.voice = v1;
        window.speechSynthesis.speak(u);
      }
      return;
    }

    if (!assistantOn) {
      assistantOn = true;
      assistantMuted = false;
      assistantSpeak(A("welcome")); // onend of this utterance starts listening
      return;
    }

    if (assistantMuted) {
      assistantMuted = false;
      startListening();
    } else {
      assistantMuted = true;
      stopListening();
      setFabState("muted");
      setStatus(A("muted"));
      if (window.speechSynthesis) {
        // Same fix as the notSupported path above: stop server audio and
        // invalidate any in-flight /tts response before speaking locally,
        // so muting mid-announcement can't layer two voices on top of
        // each other.
        if (typeof _ttsGen !== "undefined") _ttsGen++;
        if (typeof _ttsAudioEl !== "undefined") _ttsAudioEl.pause();
        if (typeof ttsBusy !== "undefined") ttsBusy = false;
        window.speechSynthesis.cancel();
        var uu = new SpeechSynthesisUtterance(A("muted"));
        uu.lang = assistantLangCode();
        var v2 = _pickVoiceFor(assistantLangCode());
        if (v2) uu.voice = v2;
        window.speechSynthesis.speak(uu);
      }
    }
  };

  // Lets other features that need the microphone to themselves (currently:
  // Object Finder's own "tap to speak the item name" button) pause this
  // always-on background listener instead of both fighting over the one
  // SpeechRecognition session the browser allows at a time.
  window.suspendAssistantMic = function () {
    if (assistantSuspended) return;
    assistantSuspended = true;
    stopListening();
  };
  window.resumeAssistantMic = function () {
    if (!assistantSuspended) return;
    assistantSuspended = false;
    if (assistantOn && !assistantMuted) startListening();
  };
})();
