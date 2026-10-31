/* Plataforma Educativa — frontend vanilla JS (sin framework).
 * Usa fetch() contra la API REST y guarda el token en localStorage.
 */
"use strict";

var TOKEN_KEY = "plataforma_educativa_token";

// ------------------------------------------------------------------
// Utilidades
// ------------------------------------------------------------------
function $(id) { return document.getElementById(id); }

function api(path, opts) {
  opts = opts || {};
  var headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
  if (getToken()) headers["X-Auth-Token"] = getToken();
  var init = { method: opts.method || "GET", headers: headers };
  if (opts.body !== undefined) init.body = JSON.stringify(opts.body);
  return fetch(path, init).then(function (res) {
    if (res.status === 401) { showAuth(); throw new Error("Sesión expirada"); }
    return res.json().then(function (data) {
      data.__status = res.status;
      return data;
    });
  });
}

function getToken() { return localStorage.getItem(TOKEN_KEY) || ""; }
function setToken(t) { localStorage.setItem(TOKEN_KEY, t); }
function clearToken() { localStorage.removeItem(TOKEN_KEY); }

function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}

// esc() neutraliza HTML pero no esquemas peligrosos (javascript:, data:).
// Todo href construido con datos del servidor pasa por aquí.
function safeUrl(u) {
  var s = String(u == null ? "" : u).trim();
  return /^https?:\/\//i.test(s) ? s : "#";
}

function isoWeek(d) {
  var date = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  var day = date.getUTCDay() || 7;
  date.setUTCDate(date.getUTCDate() + 4 - day);
  var yearStart = new Date(Date.UTC(date.getUTCFullYear(), 0, 1));
  var week = Math.ceil((((date - yearStart) / 86400000) + 1) / 7);
  return date.getUTCFullYear() + "-W" + String(week).padStart(2, "0");
}

var estadoLabel = {
  not_seen: "Sin ver", learning: "En curso", test_passed: "Aprobado", mastered: "Dominado"
};

// ------------------------------------------------------------------
// La ciudad del saber (M14): el conocimiento como mapa que se ilumina.
// Niebla: los barrios lejanos se insinúan; cada lote construido alumbre.
// Lore: la historia del barrio se revela al entrar (motor de curiosidad).
// ------------------------------------------------------------------
var CITY_LORE = {
  etica: "La casa en común: el barrio donde la ciudad aprende PARA QUÉ se construye. Aquí se habla claro y sin disfraces; los nombres elegantes viven al final de la calle.",
  matematicas: "Los números fueron la primera lengua de la ciudad: medir, repartir, contar lo que importa. Cada fórmula es un puente entre dos veredas.",
  naturaleza: "El barrio verde: la ciudad no está SOBRE la tierra, está EN ella. Aquí se estudia el agua, el suelo y los ciclos que nos sostienen.",
  higiene: "Las murallas de la salud: pequeñas decisiones diarias que protegen al barrio entero. Limpiar, dormir, moverte: eso también es arquitectura.",
  relaciones: "Las plazas y los salones: la ciudad se hace entre personas. Empatía, escucha y palabra: el cemento invisible de todo lo demás.",
  computadores: "El barrio de los inventos: máquinas que aprenden a trabajar con nosotros. La llave es el criterio, no el aparato.",
  escritura: "Los escribanos de la ciudad: el pensamiento se vuelve cosa cuando se escribe. Quien escribe, deja mapa.",
  lectura: "La biblioteca central: leer es caminar por la cabeza de otros sin salir de la plaza. Se aprende a preguntar, no a repetir.",
  lenguaje: "El mercado de las palabras: hablar, escuchar, persuadir. La oratoria es la plaza hablada; el idioma, la moneda compartida."
};

var cityView = "tree";
var cityBranches = null;

function toggleCity() {
  cityView = cityView === "tree" ? "city" : "tree";
  $("btn-city-toggle").textContent = cityView === "tree" ? "🗺 La ciudad" : "🌳 El árbol";
  renderView();
}

function renderView() {
  if (!cityBranches) return;
  if (cityView === "city") renderCity(cityBranches);
  else renderTree(cityBranches);
}

function renderCity(branches) {
  var search = ($("tree-search").value || "").toLowerCase();
  var html = "";
  branches.forEach(function (br) {
    var iluminado = br.topics.some(function (t) { return t.estado !== "not_seen" || t.unlocked; });
    var visibles = br.topics.filter(function (t) {
      return !search || t.titulo.toLowerCase().indexOf(search) !== -1;
    });
    html += '<div class="city-district' + (iluminado ? " lit" : " fog") + '">' +
      '<h3>' + esc(br.nombre) + (iluminado ? "" : " <span class='muted'>· barrio por descubrir</span>") + "</h3>" +
      (iluminado ? "<p class='muted'>" + esc(br.descripcion) + "</p>" +
        "<p class='city-lore'>" + esc(CITY_LORE[br.slug] || "") + "</p>" : "");
    html += '<div class="city-lots">';
    visibles.forEach(function (t) {
      var icon = t.estado === "mastered" ? "🏛" : (t.ready_to_teach ? "✨" : t.estado === "test_passed" ? "✅" : t.estado === "learning" ? "🔨" : t.unlocked ? "◽" : "🔒");
      html += '<button class="city-lot" data-action="lot" data-topic="' + t.id + '" title="' + esc(t.titulo) + '">' +
        icon + '<span>' + esc(t.titulo) + "</span>" +
        (t.dificultad ? '<small>' + "★".repeat(t.dificultad) + "</small>" : "") + "</button>";
      // La biblioteca de la ciudad (M15): los lotes con material se leen.
      if (t.materials > 0) {
        html += '<button class="city-lot lot-library" data-action="library" data-topic="' + t.id +
          '" title="La biblioteca del lote: ' + esc(t.titulo) + '">📖</button>';
      }
    });
    html += "</div></div>";
  });
  $("tree").innerHTML = html || '<p class="muted">Sin barrios.</p>';
  bindTopicButtons();
}

function loadSuggestion() {
  api("/api/suggest").then(function (data) {
    var el = $("city-guide");
    if (!data.suggestion) {
      el.hidden = true;
      return;
    }
    var s = data.suggestion;
    el.innerHTML =
      '<b class="city-guide-label">🧭 El compañero de la ciudad sugiere:</b> ' +
      esc(s.titulo) + ' <span class="muted">· barrio de ' + esc(s.branch_nombre) +
      (s.dificultad ? ' · ' + "★".repeat(s.dificultad) : "") + "</span> " +
      '<button class="small primary" data-action="start" data-topic="' + s.topic_id + '">Empezar a construir</button>';
    el.hidden = false;
    bindTopicButtons();
  }).catch(function () { $("city-guide").hidden = true; });
}

function showTopicHint(topicId) {
  var topic = null;
  (cityBranches || []).some(function (b) {
    return b.topics.some(function (t) {
      if (t.id === topicId) { topic = t; return true; }
      return false;
    });
  });
  if (!topic) return;
  if (topic.estado === "not_seen" && topic.unlocked) startTopic(topicId);
  else if (topic.estado === "learning") openTest(topicId);
  else toggleCity(); // construir detalles, obras y triada en la vista árbol
}

var AVAILABLE_SLOTS = ["LUN 19:00", "MIE 19:00", "VIE 18:00", "SÁB 10:00"];
var selectedSlots = {};

// ------------------------------------------------------------------
// Vistas
// ------------------------------------------------------------------
function showGuest() {
  $("guest-view").hidden = false;
  $("auth-view").hidden = true;
  $("app-view").hidden = true;
  $("welcome").textContent = "";
  $("btn-entrar").hidden = false;
  $("tree-guest-note").hidden = false;
  loadPublicTree();
}

function showAuth() {
  $("guest-view").hidden = false;
  $("auth-view").hidden = false;
  $("app-view").hidden = true;
  $("auth-error").hidden = true;
  $("auth-view").scrollIntoView();
}

function showApp() {
  $("guest-view").hidden = false;
  $("auth-view").hidden = true;
  $("app-view").hidden = false;
  $("btn-entrar").hidden = true;
  $("tree-guest-note").hidden = true;
}

// ------------------------------------------------------------------
// Carga general
// ------------------------------------------------------------------
function loadAll() {
  return Promise.all([
    api("/api/me"),
    api("/api/tree"),
    api("/api/availability"),
    api("/api/meetings")
  ]).then(function (res) {
    renderUser(res[0].user);
    renderProgress(res[0].branches);
    cityBranches = res[1].branches;
    renderView();
    loadSuggestion();
    renderAvailability(res[2].availability || []);
    renderMeetings(res[3].meetings || []);
    toggleCoordinator(res[0].user.is_coordinator);
  }).catch(console.error);
}

function renderUser(user) {
  $("welcome").textContent = "Hola, " + user.username + (user.is_coordinator ? " · coordinador" : "");
}

function renderProgress(branches) {
  var html = "";
  branches.forEach(function (b) {
    html += '<div class="progress-row">' +
      '<span class="progress-name">' + esc(b.nombre) + "</span>" +
      '<span class="progress-bar"><span class="progress-fill" style="width:' + b.progress_pct + '%"></span></span>' +
      '<span class="progress-num">' + b.progress_pct + "% (" + b.topics_passed + "/" + b.topics_total + ")</span>" +
      "</div>";
  });
  $("progress").innerHTML = html || '<p class="muted">Sin datos.</p>';
}

function renderTree(branches) {
  var search = ($("tree-search").value || "").toLowerCase();
  var html = "";
  branches.forEach(function (br, bi) {
    var open = bi === 0;
    html += '<div class="branch">' +
      '<button class="branch-header" data-toggle="branches-' + br.id + '">' +
      '<span>' + esc(br.nombre) + "</span><small>" + esc(br.descripcion) + "</small></button>" +
      '<div id="branches-' + br.id + '" class="branch-body"' + (open ? "" : " hidden") + ">";
    br.topics.forEach(function (t) {
      if (search && t.titulo.toLowerCase().indexOf(search) === -1) return;
      html += renderTopic(t);
    });
    html += "</div></div>";
  });
  $("tree").innerHTML = html;

  document.querySelectorAll("[data-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var el = $(btn.getAttribute("data-toggle"));
      if (el) el.hidden = !el.hidden;
    });
  });

  bindTopicButtons();
}

function renderTopic(t) {
  var locked = !t.unlocked;
  var st = t.estado;
  var actions = "";
  var showTeach = st === "test_passed" || st === "mastered";
  // La biblioteca de la ciudad (M15): si el lote tiene material, se lee.
  if (t.materials > 0) {
    actions += '<button class="small" data-action="library" data-topic="' + t.id + '">📖 Guía</button>';
  }
  if (st === "not_seen" || st === "learning") {
    if (!locked) {
      actions += '<button class="small" data-action="start" data-topic="' + t.id + '">Empezar</button>';
      actions += '<button class="small primary" data-action="test" data-topic="' + t.id + '">Hacer test</button>';
    } else {
      actions += '<span class="hint">🔒 primero aprueba el prerrequisito</span>';
    }
  } else {
    if (!locked) actions += '<button class="small primary" data-action="test" data-topic="' + t.id + '">Rehacer test</button>';
    if (showTeach) {
      if (t.evidence) {
        actions += '<button class="small" data-action="evidence-view" data-topic="' + t.id + '" title="' + esc(t.evidence.titulo) + '">🎁 Ver mi material</button>';
      } else {
        actions += '<button class="small" data-action="evidence" data-topic="' + t.id + '">Aportar material</button>';
      }
    }
  }
  var label = t.ready_to_teach ? "Listo para enseñar" : (estadoLabel[st] || st);
  var badge = st === "mastered" ? "badge mastered" : (t.ready_to_teach ? "badge ready" : (st === "test_passed" ? "badge passed" : "badge"));
  return '<div class="topic">' +
    '<div class="topic-main">' +
    '<div class="topic-title">' + esc(t.titulo) + (t.dificultad ? ' <span class="diff">' + "★".repeat(t.dificultad) + "</span>" : "") + "</div>" +
    '<div class="topic-sub">' + esc(t.descripcion) + " · " + t.questions + " preguntas" + (locked ? " · 🔒 prerrequisito" : "") + "</div>" +
    "</div>" +
    '<span class="' + badge + '">' + esc(label) + "</span>" +
    (st !== "not_seen" ? '<span class="score">' + (t.score == null ? "" : t.score + "%") + "</span>" : "") +
    '<div class="topic-actions">' + actions + "</div>" +
    "</div>";
}

function bindTopicButtons() {
  document.querySelectorAll("[data-action]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var action = btn.getAttribute("data-action");
      var topicId = Number(btn.getAttribute("data-topic"));
      if (action === "start") startTopic(topicId, btn);
      else if (action === "test") openTest(topicId);
      else if (action === "mentor") requestMentorship(topicId);
      else if (action === "evidence") openEvidence(topicId);
      else if (action === "evidence-view") openEvidenceView(topicId);
      else if (action === "library") openLibrary(topicId);
      else if (action === "lot") showTopicHint(topicId);
    });
  });
}

function toggleCoordinator(isCoordinator) {
  $("coordinator-zone").hidden = !isCoordinator;
}

// ------------------------------------------------------------------
// Acciones de tema
// ------------------------------------------------------------------
function startTopic(topicId, btn) {
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Construyendo…";
  }
  api("/api/topics/" + topicId + "/start", { method: "POST", body: {} })
    .then(function (data) {
      if (data.__status === 403) { alert(data.error); return; }
      loadAll();  // el lote pasa a 🔨 y el compañero propone lo siguiente
    })
    .catch(console.error);
}

function requestMentorship(topicId) {
  api("/api/topics/" + topicId + "/request-mentorship", { method: "POST", body: {} })
    .then(function (data) {
      alert(data.message || "Solicitud enviada.");
      loadAll();
    })
    .catch(console.error);
}

// ------------------------------------------------------------------
// Test
// ------------------------------------------------------------------
var testTopic = null;

function openTest(topicId) {
  api("/api/topics/" + topicId).then(function (data) {
    if (data.__status === 404) { alert(data.error); return; }
    testTopic = topicId;
    $("test-title").textContent = "Test: " + data.titulo;
    var html = "";
    data.preguntas.forEach(function (q, i) {
      html += '<div class="question"><p>' + (i + 1) + ". " + esc(q.pregunta) + "</p>";
      q.opciones.forEach(function (opt, j) {
        html += '<label class="option"><input type="radio" name="q-' + i + '" value="' + j + '"> ' + esc(opt) + "</label>";
      });
      // La explicación NO se muestra antes de responder (se revelaría la
      // respuesta); aparece como corrección tras enviar.
      html += "</div>";
    });
    $("test-body").innerHTML = html || '<p class="muted">Sin preguntas.</p>';
    $("test-modal").hidden = false;
  });
}

function closeTest() { $("test-modal").hidden = true; testTopic = null; }

// ------------------------------------------------------------------
// Material de enseñanza (M13): la vacuación sin muros
// ------------------------------------------------------------------
var evidenceTopic = null;

function openEvidence(topicId) {
  evidenceTopic = topicId;
  $("evidence-tipo").value = "texto";
  $("evidence-titulo").value = "";
  $("evidence-url").value = "";
  $("evidence-texto").value = "";
  $("evidence-error").hidden = true;
  $("evidence-modal").hidden = false;
}

function closeEvidence() { $("evidence-modal").hidden = true; evidenceTopic = null; }

function submitEvidence() {
  if (!evidenceTopic) return;
  var payload = {
    tipo: $("evidence-tipo").value,
    titulo: $("evidence-titulo").value.trim(),
    url: $("evidence-url").value.trim(),
    texto: $("evidence-texto").value.trim()
  };
  if (!payload.titulo) { $("evidence-error").textContent = "Dales un título a tu material."; $("evidence-error").hidden = false; return; }
  if (payload.tipo === "texto" && !payload.texto) { $("evidence-error").textContent = "Para texto, escribe el contenido."; $("evidence-error").hidden = false; return; }
  if (payload.tipo !== "texto" && !payload.url) { $("evidence-error").textContent = "Pega la dirección (URL) del archivo."; $("evidence-error").hidden = false; return; }

  $("btn-evidence-submit").disabled = true;
  api("/api/topics/" + evidenceTopic + "/evidence", { method: "POST", body: payload })
    .then(function (data) {
      $("btn-evidence-submit").disabled = false;
      if (data.__status === 201) { closeEvidence(); loadAll(); }
      else {
        $("evidence-error").textContent = data.error || "No se pudo guardar.";
        $("evidence-error").hidden = false;
      }
    })
    .catch(function () {
      $("btn-evidence-submit").disabled = false;
      $("evidence-error").textContent = "Error de conexión.";
      $("evidence-error").hidden = false;
    });
}

function submitTest() {
  var testBody = $("test-body");
  var radios = testBody.querySelectorAll('input[type="radio"]:checked');
  var byName = {};
  radios.forEach(function (r) { byName[r.name] = Number(r.value); });
  var count = testBody.querySelectorAll(".question").length;
  var answers = [];
  for (var i = 0; i < count; i++) answers.push(byName["q-" + i] != null ? byName["q-" + i] : -1);

  api("/api/topics/" + testTopic + "/test", { method: "POST", body: { answers: answers } })
    .then(function (data) {
      closeTest();
      celebrate(data.passed, data.correct, data.total, data.score);
      loadAll();
    })
    .catch(console.error);
}

// ------------------------------------------------------------------
// La Biblioteca de la Ciudad (M15): guías propias y enlaces al mundo.
// El mini-markdown es deliberadamente mínimo (títulos en negrita, listas,
// citas) — la biblioteca es un mapa, no un curso entero.
// ------------------------------------------------------------------
var libraryTopic = null;
var libraryTopicTitle = "";
// Lengua de la biblioteca (estructura i18n): `null` deja decidir al servidor
// (users.idioma, por defecto es). La elección de aquí vale también para el
// invitado —la biblioteca es lectura pública— y, con sesión, viaja al servidor.
var libraryLang = null;

function langPref() {
  if (libraryLang) return libraryLang;
  try { return localStorage.getItem("maxo_lib_lang") || null; } catch (e) { return null; }
}

function libraryUrl(topicId) {
  var lang = langPref();
  return "/api/topics/" + topicId + "/materials" + (lang ? "?lang=" + encodeURIComponent(lang) : "");
}

function chooseLibraryLanguage(lang) {
  libraryLang = lang;
  try { localStorage.setItem("maxo_lib_lang", lang); } catch (e) { /* sin almacenamiento, igual funciona */ }
  if (getToken()) {
    api("/api/me/idioma", { method: "POST", body: { idioma: lang } }).catch(function () {});
  }
  renderLibraryListFromServer();
}

function findTopic(topicId) {
  var found = null;
  (cityBranches || []).some(function (b) {
    return b.topics.some(function (t) {
      if (t.id === topicId) { found = t; return true; }
      return false;
    });
  });
  return found;
}

function mdInline(s) {
  return s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
          .replace(/\*([^*]+)\*/g, "<em>$1</em>");
}

function renderMarkdown(md) {
  var safe = esc(md);
  var lines = safe.split("\n");
  var html = "";
  var inList = false;
  lines.forEach(function (line) {
    var t = line.trim();
    if (t === "") { if (inList) { html += "</ul>"; inList = false; } return; }
    if (t.indexOf("> ") === 0) {
      if (inList) { html += "</ul>"; inList = false; }
      html += "<blockquote>" + mdInline(t.slice(2)) + "</blockquote>";
      return;
    }
    if (t.indexOf("- ") === 0) {
      if (!inList) { html += "<ul>"; inList = true; }
      html += "<li>" + mdInline(t.slice(2)) + "</li>";
      return;
    }
    if (inList) { html += "</ul>"; inList = false; }
    html += "<p>" + mdInline(t) + "</p>";
  });
  if (inList) html += "</ul>";
  return html;
}

function openLibrary(topicId) {
  libraryTopic = topicId;
  var topic = findTopic(topicId);
  libraryTopicTitle = topic ? topic.titulo : "";
  $("library-topic").textContent = "Lote: " + libraryTopicTitle;
  api(libraryUrl(topicId)).then(function (data) {
    renderLibraryList(data.materials || []);
    $("library-modal").hidden = false;
  }).catch(console.error);
}

function renderLibraryList(materials) {
  var html = "";
  var guias = materials.filter(function (m) { return m.tipo === "guia"; });
  var enlaces = materials.filter(function (m) { return m.tipo === "enlace"; });
  var lang = langPref() || "es";
  html += '<div class="lib-lang"><span class="muted">Biblioteca en:</span>' +
    '<button class="ghost small' + (lang === "es" ? " primary" : "") + '" data-lang="es">Español</button>' +
    '<button class="ghost small' + (lang === "zh" ? " primary" : "") + '" data-lang="zh">中文</button></div>';
  if (!materials.length) {
    html = '<p class="muted">Esta biblioteca se está sembrando. Mientras tanto, el test te lleva de la mano.</p>';
  } else {
    if (guias.length) {
      html += '<h3 class="lib-section">📖 Guías de la ciudad <span class="muted">(nuestras, llegan al instante)</span></h3><div class="lib-list">';
      guias.forEach(function (g) {
        html += '<div class="lib-item"><div class="lib-item-main"><strong>' + esc(g.titulo) +
          "</strong><span class='muted'> por " + esc(g.autor) + "</span></div>" +
          '<button class="small primary" data-read="' + g.id + '">Leer</button></div>';
      });
      html += "</div>";
    }
    if (enlaces.length) {
      html += '<h3 class="lib-section">🌍 El mundo <span class="muted">(fuentes externas)</span></h3><div class="lib-list">';
      enlaces.forEach(function (e) {
        html += '<div class="lib-item"><strong>' + esc(e.titulo) + "</strong>" +
          '<a class="link-btn" href="' + esc(safeUrl(e.url)) + '" target="_blank" rel="noopener noreferrer">Abrir ↗</a></div>';
      });
      html += "</div>";
    }
  }
  var q = encodeURIComponent(libraryTopicTitle);
  html += '<h3 class="lib-section">🔎 Buscar más profundo <span class="muted">(el mundo es grande, la ciudad te da el mapa)</span></h3><div class="lib-list">' +
    '<a class="link-btn" href="https://es.khanacademy.org/search?page_search_query=' + q + '" target="_blank" rel="noopener noreferrer">Khan Academy 🔎</a>' +
    '<a class="link-btn" href="https://www.youtube.com/results?search_query=' + q + '" target="_blank" rel="noopener noreferrer">YouTube 🔎</a></div>';
  $("library-body").innerHTML = html;
  document.querySelectorAll("[data-read]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      openMaterial(Number(btn.getAttribute("data-read")));
    });
  });
  document.querySelectorAll("[data-lang]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      chooseLibraryLanguage(btn.getAttribute("data-lang"));
    });
  });
}

function openMaterial(materialId) {
  api("/api/materials/" + materialId).then(function (data) {
    var m = data.material || {};
    var html = '<button class="ghost small" data-back="1">📚 Volver a la lista</button>' +
      '<div class="lib-read"><h3>' + esc(m.titulo) + "</h3>" +
      "<p class='muted'>" + esc(m.autor) + "</p>" +
      renderMarkdown(m.contenido || "(sin contenido todavía)") + "</div>";
    $("library-body").innerHTML = html;
    document.querySelector("[data-back]").addEventListener("click", function () {
      renderLibraryListFromServer();
    });
  }).catch(console.error);
}

function renderLibraryListFromServer() {
  if (!libraryTopic) return;
  api(libraryUrl(libraryTopic)).then(function (data) {
    renderLibraryList(data.materials || []);
  });
}

function openEvidenceView(topicId) {
  var topic = findTopic(topicId);
  var ev = topic ? topic.evidence : null;
  var html = "";
  if (!ev) {
    html = '<p class="muted">Aún no has aportado material en este lote.</p>';
  } else if (ev.tipo === "texto") {
    html = '<div class="lib-read"><h3>' + esc(ev.titulo) +
      '</h3><p class="prewrap">' + esc(ev.texto || "") + "</p></div>";
  } else {
    html = '<div class="lib-read"><h3>' + esc(ev.titulo) + "</h3>" +
      "<p class='muted'>Tipo: " + esc(ev.tipo) + "</p>" +
      '<a class="link-btn" href="' + esc(safeUrl(ev.url)) + '" target="_blank" rel="noopener noreferrer">Abrir mi material ↗</a></div>';
  }
  $("evidence-view-body").innerHTML = html;
  $("evidence-view-modal").hidden = false;
}

// ------------------------------------------------------------------
// Compartir la luz (M15): muro de luces con opt-in retractable y SIN
// ranking — el orden lo da el abecedario, jamás el puntaje.
// ------------------------------------------------------------------
function openLights() {
  $("lights-body").innerHTML = '<p class="muted">Encendiendo luces…</p>';
  $("lights-modal").hidden = false;
  api("/api/me").then(function (me) {
    var on = !!(me.user || {}).share_progress;
    $("lights-toggle-input").checked = on;
    updateLightsLabel(on);
  }).catch(console.error);
  loadLights();
}

function updateLightsLabel(on) {
  $("lights-toggle-label").textContent = on ? "Mi luz está encendida 🌟" : "Mi luz está apagada";
}

function loadLights() {
  api("/api/community/lights").then(renderLights).catch(console.error);
}

function renderLights(data) {
  var html = '<div class="lights-summary"><span class="light-big">🏮 ' +
    data.total_lights + "</span> luces encendidas hoy en la ciudad</div>";
  if (data.by_branch.some(function (b) { return b.lights > 0; })) {
    html += '<div class="chips">';
    data.by_branch.forEach(function (b) {
      if (b.lights > 0) {
        html += '<span class="chip on">' + esc(b.nombre) + ": " + b.lights +
          " luz" + (b.lights > 1 ? "es" : "") + "</span>";
      }
    });
    html += "</div>";
  }
  if (!data.lights.length) {
    html += '<p class="muted">Nadie ha encendido su luz todavía. Puedes ser quien alumbre el primer barrio.</p>';
  } else {
    html += '<div class="lights-grid">';
    data.lights.forEach(function (l) {
      var barrios = l.branches.filter(function (b) { return b.pct > 0; })
        .map(function (b) { return esc(b.nombre) + " " + b.pct + "%"; }).join(" · ");
      html += '<div class="light-card"><h3>🎇 ' + esc(l.username) + "</h3>" +
        '<p class="muted">' + (barrios || "recién llegada, construyendo su primer lote") + "</p>" +
        "<p><span class='badge passed'>" + l.mastered_total + " dominado" + (l.mastered_total === 1 ? "" : "s") +
        "</span>" + (l.best_score != null ? " <span class='badge mastered'>mejor nota " + l.best_score + "%</span>" : "") +
        "</p></div>";
    });
    html += "</div>";
  }
  html += '<p class="muted">El muro se ordena por el abecedario: en la ciudad nadie va primero que nadie.</p>';
  $("lights-body").innerHTML = html;
}

// ------------------------------------------------------------------
// El repaso de lo aprendido (lo que el corpus llama "rondas anti-δ"):
// la base nunca se gradúa. Lo dominado no se borra, pero se oxida si no se
// visita. Repasar devuelve el brillo y no castiga: cuidado, nunca examen.
// ------------------------------------------------------------------
function openRounds() {
  $("rounds-body").innerHTML = '<p class="muted">Mirando qué piezas piden repaso…</p>';
  $("rounds-modal").hidden = false;
  loadRounds();
}

function loadRounds() {
  api("/api/me/rounds").then(renderRounds).catch(function (err) {
    $("rounds-body").innerHTML = '<p class="error">No pudimos mirar tus piezas: ' +
      esc(err && err.message ? err.message : "error de conexión") + "</p>";
  });
}

function semanasSinTocar(iso) {
  if (!iso) return null;
  var dias = Math.floor((Date.now() - new Date(iso).getTime()) / 86400000);
  return Math.max(0, Math.floor(dias / 7));
}

function renderRounds(data) {
  var lots = data.lots || [];
  var pendientes = lots.filter(function (l) { return l.needs_round; });
  var alDia = lots.filter(function (l) { return !l.needs_round; });

  var html = '<p class="muted">Lo que dominaste no se borra, pero se oxida si no ' +
    "lo visitas. Estas piezas llevan tiempo sin tocarse: repasarlas no te quita " +
    "nada y te devuelve el brillo. No es un examen, es cuidado.</p>";

  if (!lots.length) {
    html += '<p class="muted">Todavía no tienes piezas dominadas. Cuando construyas ' +
      "la primera, aquí vas a poder mantenerla viva.</p>";
    $("rounds-body").innerHTML = html;
    return;
  }

  if (!pendientes.length) {
    html += '<p class="rounds-ok">✨ Todo al día: ninguna pieza pide repaso todavía.</p>';
  } else {
    html += "<h3>" + pendientes.length + " pieza" + (pendientes.length === 1 ? "" : "s") +
      " pide" + (pendientes.length === 1 ? "" : "n") + " repaso</h3>" + '<div class="list">';
    pendientes.forEach(function (l) {
      var semanas = semanasSinTocar(l.updated_at);
      var detalle = esc(l.branch) + " · " + estadoLabel[l.estado];
      if (semanas) {
        detalle += " · " + semanas + " semana" + (semanas === 1 ? "" : "s") + " sin tocarlo";
      }
      if (l.rounds) {
        detalle += " · repasado " + l.rounds + " vez" + (l.rounds === 1 ? "" : "es");
      }
      html += '<div class="round-item"><div><b>' + esc(l.titulo) + "</b>" +
        '<div class="muted">' + detalle + "</div></div>" +
        '<button class="small primary" data-round="' + l.topic_id + '">Repasar</button></div>';
    });
    html += "</div>";
  }

  if (alDia.length) {
    html += '<p class="muted">' + alDia.length + " pieza" + (alDia.length === 1 ? "" : "s") +
      " al día.</p>";
  }
  $("rounds-body").innerHTML = html;
  bindRoundButtons();
}

function bindRoundButtons() {
  Array.prototype.forEach.call(
    $("rounds-body").querySelectorAll("[data-round]"),
    function (btn) {
      btn.addEventListener("click", function () {
        doRound(btn.getAttribute("data-round"), btn);
      });
    }
  );
}

function doRound(topicId, btn) {
  btn.disabled = true;
  btn.textContent = "Repasando…";
  api("/api/topics/" + topicId + "/round", { method: "POST" }).then(function (data) {
    if (data.error) {
      btn.disabled = false;
      btn.textContent = "Repasar";
      $("rounds-body").insertAdjacentHTML("afterbegin",
        '<p class="error">' + esc(data.error) + "</p>");
      return;
    }
    loadRounds();
    if (getToken()) loadAll();
  }).catch(function () {
    btn.disabled = false;
    btn.textContent = "Repasar";
  });
}

// ------------------------------------------------------------------
// Celebración (guardarraíl: jamás un ranking; la ciudad se ilumina junta)
// ------------------------------------------------------------------
function celebrate(passed, correct, total, score) {
  $("celebrate-title").textContent = passed ? "¡La ciudad se iluminó! 🌟" : "Todavía no, y eso también enseña";
  $("celebrate-body").textContent = passed
    ? correct + "/" + total + " (" + score + "%). Un lote más iluminado en tu barrio. El camino se hace al andar."
    : correct + "/" + total + " (" + score + "%). El lote se aprueba con 70%; hoy te llevas el aprendizaje — la ciudad te espera, sin prisa.";
  $("celebrate-modal").hidden = false;
}

// ------------------------------------------------------------------
// Disponibilidad
// ------------------------------------------------------------------
function renderAvailability(list) {
  var week = $("av-week").value || isoWeek(new Date());
  $("av-week").value = week;
  var current = {};
  var found = list.find(function (a) { return a.week === week; });
  if (found) found.slots.forEach(function (s) { current[s] = true; });
  selectedSlots = current;
  var html = "";
  AVAILABLE_SLOTS.forEach(function (slot) {
    var on = selectedSlots[slot];
    html += '<button class="chip' + (on ? " on" : "") + '" data-slot="' + esc(slot) + '">' + esc(slot) + "</button>";
  });
  $("slot-chips").innerHTML = html;
  document.querySelectorAll("[data-slot]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var s = btn.getAttribute("data-slot");
      selectedSlots[s] = !selectedSlots[s];
      btn.classList.toggle("on", !!selectedSlots[s]);
    });
  });
}

// ------------------------------------------------------------------
// Reuniones
// ------------------------------------------------------------------
function renderMeetings(meetings) {
  var html = meetings.map(function (m) {
    var parts = '<div class="meeting">' +
      '<div class="meeting-title">' + esc(m.topic_titulo) + " · " + esc(m.branch_nombre) + "</div>" +
      "<div>" + esc(m.fecha) + " " + esc(m.hora_inicio) + " · " + m.participants_count + "/8" +
      " · monitor: " + (m.monitor_username ? esc(m.monitor_username) : "—") + " · " + esc(m.estado) + "</div>" +
      '<div class="topic-actions"><button class="small" data-join="' + m.id + '">Unirme</button></div>' +
      (m.monitor_username ? '<div class="topic-actions"><button class="small" data-attend="' + m.id + '">Marcar asistencia</button></div>' : "") +
      "</div>";
    return parts;
  }).join("");
  $("my-meetings").innerHTML = html || '<p class="muted">No hay reuniones esta semana.</p>';

  document.querySelectorAll("[data-join]").forEach(function (btn) {
    btn.addEventListener("click", function () { joinMeeting(Number(btn.getAttribute("data-join"))); });
  });
  document.querySelectorAll("[data-attend]").forEach(function (btn) {
    btn.addEventListener("click", function () { attendMeeting(Number(btn.getAttribute("data-attend"))); });
  });
}

function loadMeetings() {
  api("/api/meetings").then(function (data) { renderMeetings(data.meetings || []); });
}

function joinMeeting(id) {
  api("/api/meetings/" + id + "/join", { method: "POST", body: {} }).then(function (data) {
    if (data.__status === 409) { alert(data.error); return; }
    loadMeetings();
  });
}

function attendMeeting(id) {
  if (!confirm("Marcar asistencia de todos los participantes?")) return;
  api("/api/meetings/" + id + "/attend", { method: "POST", body: { asistio: true } })
    .then(function () { loadMeetings(); });
}

// ------------------------------------------------------------------
// Coordinador
// ------------------------------------------------------------------
function generateWeek() {
  var week = isoWeek(new Date());
  api("/api/meetings/generate?week=" + week, { method: "POST", body: {} }).then(function (data) {
    if (data.__status === 403) { alert(data.error); return; }
    $("coordinator-output").innerHTML =
      '<p>' + (data.meetings || []).length + " reuniones generadas en " + esc(data.week) + ".</p>";
    loadMeetings();
  });
}

// ------------------------------------------------------------------
// Boot
// ------------------------------------------------------------------
function init() {
  $("login-form").addEventListener("submit", function (e) {
    e.preventDefault();
    api("/api/auth/login", {
      method: "POST",
      body: { username: $("login-username").value, password: $("login-password").value }
    }).then(function (data) {
      if (data.__status === 401) { showError(data.error); return; }
      setToken(data.token);
      showApp();
      loadAll();
    });
  });

  $("register-form").addEventListener("submit", function (e) {
    e.preventDefault();
    api("/api/auth/register", {
      method: "POST",
      body: {
        username: $("reg-username").value,
        password: $("reg-password").value,
        email: $("reg-email").value || undefined
      }
    }).then(function (data) {
      if (data.__status === 409) { showError(data.error); return; }
      if (data.__status === 400) { showError(data.error); return; }
      setToken(data.token);
      showApp();
      loadAll();
    });
  });

  $("btn-logout").addEventListener("click", function () { clearToken(); showGuest(); });

  // Invitado primero: el login es optativo, la escuela se mira sin papeles.
  $("btn-entrar").addEventListener("click", showAuth);
  $("btn-entrar-2").addEventListener("click", showAuth);
  $("btn-guest").addEventListener("click", showGuest);

  // Sin onclick inline (la CSP no permite scripts inline): el árbol/ciudad
  // se alterna con un listener propio.
  $("btn-city-toggle").addEventListener("click", toggleCity);

  $("btn-save-availability").addEventListener("click", function () {
    var slots = Object.keys(selectedSlots).filter(function (s) { return selectedSlots[s]; });
    api("/api/availability", {
      method: "POST",
      body: { week: $("av-week").value, slots: slots }
    }).then(function () { alert("Disponibilidad guardada."); });
  });

  $("btn-refresh-meetings").addEventListener("click", loadMeetings);
  $("btn-generate-week").addEventListener("click", generateWeek);
  $("btn-test-cancel").addEventListener("click", closeTest);
  $("btn-test-submit").addEventListener("click", submitTest);
  $("btn-evidence-cancel").addEventListener("click", closeEvidence);
  $("btn-evidence-submit").addEventListener("click", submitEvidence);
  $("btn-evidence-view-cancel").addEventListener("click", function () {
    $("evidence-view-modal").hidden = true;
  });
  $("btn-library-cancel").addEventListener("click", function () {
    $("library-modal").hidden = true;
  });
  $("btn-lights").addEventListener("click", openLights);
  $("btn-lights-cancel").addEventListener("click", function () {
    $("lights-modal").hidden = true;
  });
  $("btn-rounds").addEventListener("click", openRounds);
  $("btn-rounds-cancel").addEventListener("click", function () {
    $("rounds-modal").hidden = true;
  });
  $("lights-toggle-input").addEventListener("change", function () {
    var on = this.checked;
    api("/api/me/share-progress", { method: "POST", body: { on: on } }).then(function () {
      updateLightsLabel(on);
      loadLights();
    }).catch(console.error);
  });
  $("btn-celebrate-close").addEventListener("click", function () {
    $("celebrate-modal").hidden = true;
  });
  $("tree-search").addEventListener("input", function () {
    if (getToken()) { loadAll(); }
    else { renderView(); }
  });
  $("btn-buscar").addEventListener("click", buscarCiudad);
  $("buscador-q").addEventListener("keydown", function (e) {
    if (e.key === "Enter") { e.preventDefault(); buscarCiudad(); }
  });
  $("btn-lupa").addEventListener("click", function () { abrirLupa($("lupa-q").value); });
  $("lupa-q").addEventListener("keydown", function (e) {
    if (e.key === "Enter") { e.preventDefault(); abrirLupa($("lupa-q").value); }
  });

  // Puerta del OEV (M12): la identidad llega por el FRAGMENTO de la URL
  // (#jwt=...), que nunca viajó al servidor (no quedó en logs). Se captura una
  // sola vez, se guarda como token federado y se limpia la URL.
  captureFederatedJwt();

  loadSeeds();

  if (getToken()) { showApp(); loadAll(); }
  else { showGuest(); }
}

// ------------------------------------------------------------------
// Mapa público + semillas (invitado primero: lectura sin papeles)
// ------------------------------------------------------------------
function loadPublicTree() {
  api("/api/tree/public").then(function (data) {
    if (getToken()) return; // el login manda: loadAll() trae el árbol personal
    cityBranches = data.branches || [];
    renderView();
  }).catch(function (e) {
    $("tree").innerHTML = '<p class="error">El mapa no cargó: ' + esc(e.message) + "</p>";
  });
}

function loadSeeds() {
  api("/api/buscador/seeds").then(function (data) {
    var seeds = data.seeds || [];
    if (!seeds.length) {
      $("seeds-list").innerHTML = '<p class="muted">Aún no hay semillas sembradas.</p>';
      return;
    }
    var html = "";
    seeds.forEach(function (s) {
      var ok = !!s.verificada;
      html += '<div class="lib-item"><div class="lib-item-main">' +
        "<div>" + (ok ? "✅" : "⏳") + " <strong>" + esc(s.titulo || s.url) + "</strong></div>" +
        '<a class="muted" href="' + esc(safeUrl(s.url)) + '" target="_blank" rel="noopener noreferrer">' + esc(s.url) + "</a>" +
        "</div></div>";
    });
    $("seeds-list").innerHTML = html;
  }).catch(function (e) {
    $("seeds-list").innerHTML = '<p class="error">Las semillas no cargaron: ' + esc(e.message) + "</p>";
  });
}

// ------------------------------------------------------------------
// Identidad federada desde la Maxocracia (:5001) — Una sola puerta
// ------------------------------------------------------------------
function captureFederatedJwt() {
  var m = location.hash.match(/^#jwt=([^&]+)/);
  if (!m) return;
  try {
    var jwt = decodeURIComponent(m[1]);
    if (jwt && jwt.split(".").length === 3) {
      setToken(jwt);
      history.replaceState(null, "", location.pathname + location.search);
      console.info("Identidad federada del OEV capturada (JWT de Maxocracia).");
    }
  } catch (e) {
    console.warn("Fragmento federado inválido, se ignora.", e);
  }
}

// ------------------------------------------------------------------
// El buscador de la ciudad (B3): lo propio primero, todo etiquetado.
// Bandas con razones (P3/P4) y "por qué veo esto" siempre a la vista.
// ------------------------------------------------------------------
var BANDA_LABEL = {
  verificada: "✅ Verificada",
  rastreable: "🔎 Rastreable",
  desconocida: "❓ Desconocida"
};

function buscarCiudad() {
  var q = ($("buscador-q").value || "").trim();
  if (!q) {
    $("buscador-resultados").innerHTML = '<p class="muted">Escribe qué quieres aprender y pulsa Buscar.</p>';
    $("buscador-porque").hidden = true;
    return;
  }
  $("buscador-resultados").innerHTML = '<p class="muted">Buscando en la ciudad…</p>';
  api("/api/buscador?q=" + encodeURIComponent(q)).then(renderBuscador).catch(function (e) {
    $("buscador-resultados").innerHTML = '<p class="error">La búsqueda falló: ' + esc(e.message) + "</p>";
  });
}

function renderBuscador(data) {
  var items = data.resultados || [];
  var html = "";
  if (!items.length) {
    html = '<p class="muted">La ciudad aún no sabe de eso. Prueba con otra palabra — o siembra el tema en tu lote.</p>';
  } else {
    items.forEach(function (r) {
      var razones = (r.razones || []).map(function (z) {
        return "<li>" + esc(z) + "</li>";
      }).join("");
      html += '<div class="lib-item buscador-item"><div class="lib-item-main">' +
        '<div><span class="banda banda-' + esc(r.banda || "desconocida") + '">' +
        esc(BANDA_LABEL[r.banda] || r.banda) + "</span> " +
        "<strong>" + esc(r.titulo) + "</strong></div>" +
        '<a class="muted" href="' + esc(safeUrl(r.url)) + '" target="_blank" rel="noopener noreferrer">' + esc(r.url) + "</a>" +
        (r.resumen ? "<p class='muted'>" + esc(r.resumen) + "</p>" : "") +
        '<ul class="razones">' + razones + "</ul>" +
        "<p class='muted'>Capa: " + esc(r.capa) + (r.fuente ? " · Fuente: " + esc(r.fuente) : "") +
        (r.nivel_score === 2 && r.motor_score ? " · 🤖 juez: " + esc(r.motor_score) : "") + "</p>" +
        (r.capa === "referencia" ? '<button class="small ghost" data-lupa-url="' + esc(r.url) + '">🔍 lupa</button>' : "") +
        "</div></div>";
    });
  }
  if (items.length && !getToken() && !localStorage.getItem("escuela_nudge_visto")) {
    localStorage.setItem("escuela_nudge_visto", "1");
    $("buscador-resultados").innerHTML =
      '<div class="lib-item nudge">🌱 La ciudad encontró algo para ti. ' +
      '<button id="btn-nudge-entrar" class="small primary" type="button">Entra para guardar tu camino</button></div>' + html;
    $("btn-nudge-entrar").addEventListener("click", showAuth);
  } else {
    $("buscador-resultados").innerHTML = html;
  }
  document.querySelectorAll("[data-lupa-url]").forEach(function (btn) {
    btn.addEventListener("click", function () { abrirLupa(btn.getAttribute("data-lupa-url")); });
  });
  var capas = Object.keys(data.por_capa || {}).map(function (c) {
    return esc(c) + " (" + data.por_capa[c] + ")";
  }).join(", ") || "ninguna";
  var fallos = (data.motores_fail_open || []).map(esc).join(", ") || "ninguno (todo en pie)";
  var orden = (data.orden_capas || []).map(esc).join(" → ") || "";
  $("buscador-porque-body").innerHTML =
    "<p>Capas que respondieron: <strong>" + capas + "</strong></p>" +
    (orden ? "<p>Orden: lo propio primero — <strong>" + orden + "</strong></p>" : "") +
    "<p>Motores caídos (siguió sin ellos): <strong>" + fallos + "</strong></p>" +
    "<p>" + esc(data.principios || "") + "</p>";
  $("buscador-porque").hidden = false;
}

// ------------------------------------------------------------------
// La Lupa de la ciudad (B6: Ojo Claro + Disenso) — meta-panorama y diff.
// Hechos contados, lectura humana: la máquina muestra, tú juzgas.
// ------------------------------------------------------------------
function tituloLupa(url) {
  var m = String(url || "").split("/wiki/")[1] || "";
  try { m = decodeURIComponent(m); } catch (e) { /* se usa crudo */ }
  return m.split("#")[0].split("?")[0].replace(/_/g, " ").trim();
}

function abrirLupa(titulo) {
  var t = (titulo || "").trim();
  if (t.indexOf("/wiki/") >= 0) t = tituloLupa(t);
  if (!t) return;
  $("lupa-q").value = t;
  $("lupa-resultado").innerHTML = '<p class="muted">Examinando el historial…</p>';
  var panel = document.querySelector("#lupa-resultado").closest(".panel");
  if (panel && panel.scrollIntoView) panel.scrollIntoView({ behavior: "smooth", block: "start" });
  api("/api/buscador/lupa?titulo=" + encodeURIComponent(t) + "&limite=50").then(renderLupa).catch(function (e) {
    $("lupa-resultado").innerHTML = '<p class="error">La lupa falló: ' + esc(e.message) + "</p>";
  });
}

function renderLupa(p) {
  var html = "<h3>" + esc(p.titulo) + "</h3>";
  if ((p.proteccion || []).length) {
    html += '<p><span class="banda banda-rastreable">🔒 Protegido: ' +
      esc(p.proteccion.map(function (x) { return x.tipo + "/" + x.nivel; }).join(", ")) + "</span></p>";
  }
  html += "<p class='muted'>Muestra: " + p.muestra + " revisiones · " +
    esc(p.ultima_vista || "?") + " → " + esc(p.primera_vista || "?") + "<br>" +
    "Revertidas: <strong>" + p.revertidas + "</strong> (" + (p.proporcion_reversiones * 100).toFixed(1) + "%) · " +
    "Anónimas: <strong>" + p.anonimas + "</strong></p>";
  if (p.indicios_guerra) {
    html += '<p><span class="banda banda-desconocida">⚔️ Indicios de guerra de ediciones: muchas reversiones — lee con lupa doble</span></p>';
  }
  html += "<p class='muted'>Top editores: " + p.top_editores.map(function (e) {
    return esc(e.usuario) + " (" + e.ediciones + (e.bot ? ", bot" : "") + ")";
  }).join(" · ") + "</p>";
  if ((p.saltos_tamano || []).length) {
    html += "<p class='muted'>Saltos de tamaño: " + p.saltos_tamano.map(function (s) {
      return (s.delta > 0 ? "+" : "") + s.delta + " por " + esc(s.usuario);
    }).join(" · ") + "</p>";
  }
  html += '<div class="lib-list">' + (p.revisiones || []).map(function (r, i) {
    return '<div class="lib-item"><div class="lib-item-main">' +
      "<label><input type='radio' name='lupa-de' value='" + r.revid + "'> de</label> " +
      "<label><input type='radio' name='lupa-a' value='" + r.revid + "'" + (i === 0 ? " checked" : "") + "> a</label> " +
      "<strong>" + esc(r.usuario) + (r.anonimo ? " (anónimo)" : "") + "</strong> " +
      "<span class='muted'>" + esc(r.fecha || "") + " · " + esc(r.resumen || "(sin resumen)") + "</span>" +
      (r.reversion ? ' <span class="banda banda-rastreable">↩ reversión</span>' : "") +
      "</div></div>";
  }).join("") + "</div>" +
    '<button class="secondary small" id="btn-lupa-diff">Comparar revisiones</button>' +
    '<div id="lupa-diff"></div>';
  $("lupa-resultado").innerHTML = html;
  $("btn-lupa-diff").addEventListener("click", function () {
    var de = document.querySelector("input[name='lupa-de']:checked");
    var a = document.querySelector("input[name='lupa-a']:checked");
    if (!de || !a) return;
    $("lupa-diff").innerHTML = '<p class="muted">Comparando…</p>';
    api("/api/buscador/lupa/diff?de=" + de.value + "&a=" + a.value).then(function (d) {
      var q = d.quitadas.map(function (t) { return "<li>− " + esc(t) + "</li>"; }).join("");
      var s = d.puestas.map(function (t) { return "<li>+ " + esc(t) + "</li>"; }).join("");
      $("lupa-diff").innerHTML = "<h4>Lo quitado (" + d.n_quitadas_total + " palabras)</h4><ul class='razones'>" + (q || "<li>(nada)</li>") + "</ul>" +
        "<h4>Lo puesto (" + d.n_puestas_total + " palabras)</h4><ul class='razones'>" + (s || "<li>(nada)</li>") + "</ul>" +
        (d.truncado ? "<p class='muted'>Muestra truncada: el cambio real es mayor.</p>" : "");
    }).catch(function (e) {
      $("lupa-diff").innerHTML = '<p class="error">El diff falló: ' + esc(e.message) + "</p>";
    });
  });
}

function showError(msg) {
  $("auth-error").textContent = msg || "Error";
  $("auth-error").hidden = false;
}

init();
