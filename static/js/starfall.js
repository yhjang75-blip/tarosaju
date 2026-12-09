/*
 * 메인 화면 밤하늘 애니메이션
 * - 반짝이는 배경 별
 * - 금빛·흰빛 별(✦)이 흔들리며 떨어짐
 * - 가끔 지나가는 별똥별
 * - 화면을 누르면 그 자리에서 별이 쏟아짐
 * '동작 줄이기' 설정이면 움직이지 않는 별 한 장면만 그린다.
 */
(function () {
  "use strict";

  var canvas = document.getElementById("starfall");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var hero = canvas.parentElement;
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var W = 0, H = 0, DPR = 1;
  var sky = [], drops = [], meteors = [];
  var running = false, visible = true, last = 0, spawnAcc = 0, meteorTimer = 1.5;

  var GOLD = [243, 220, 170], WHITE = [255, 255, 255], VIOLET = [190, 175, 255];

  // ---- 빛나는 ✦ 모양을 미리 그려 둔다 (매 프레임 그리면 느리다)
  function makeSprite(rgb) {
    var s = 64, c = document.createElement("canvas");
    c.width = c.height = s;
    var g = c.getContext("2d"), m = s / 2;
    var glow = g.createRadialGradient(m, m, 0, m, m, m);
    glow.addColorStop(0, "rgba(" + rgb + ",0.55)");
    glow.addColorStop(0.25, "rgba(" + rgb + ",0.18)");
    glow.addColorStop(1, "rgba(" + rgb + ",0)");
    g.fillStyle = glow;
    g.fillRect(0, 0, s, s);
    g.fillStyle = "rgba(" + rgb + ",1)";
    g.beginPath();
    var r = s * 0.36, w = s * 0.07;
    g.moveTo(m, m - r);
    g.quadraticCurveTo(m + w, m - w, m + r, m);
    g.quadraticCurveTo(m + w, m + w, m, m + r);
    g.quadraticCurveTo(m - w, m + w, m - r, m);
    g.quadraticCurveTo(m - w, m - w, m, m - r);
    g.fill();
    g.fillStyle = "#fff";
    g.beginPath();
    g.arc(m, m, s * 0.05, 0, Math.PI * 2);
    g.fill();
    return c;
  }
  var SPRITES = [makeSprite(GOLD), makeSprite(GOLD), makeSprite(WHITE), makeSprite(VIOLET)];

  function rand(a, b) { return a + Math.random() * (b - a); }

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = hero.clientWidth;
    H = hero.clientHeight;
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    canvas.style.width = W + "px";
    canvas.style.height = H + "px";
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);

    var n = Math.min(260, Math.round((W * H) / 3800));
    sky = [];
    for (var i = 0; i < n; i++) {
      sky.push({
        x: Math.random() * W, y: Math.random() * H,
        r: Math.random() < 0.08 ? rand(1.2, 1.9) : rand(0.3, 1.1),
        phase: Math.random() * Math.PI * 2, speed: rand(0.6, 2.2),
        gold: Math.random() < 0.18
      });
    }
  }

  function maxDrops() { return W < 600 ? 40 : 75; }

  function addDrop(x, y, burst) {
    var size = burst ? rand(3, 6) : (Math.random() < 0.12 ? rand(5, 8) : rand(2, 4.5));
    drops.push({
      x: x, y: y, size: size,
      vy: burst ? rand(-60, 40) : rand(26, 60) * (0.6 + size / 10),
      vx: burst ? rand(-80, 80) : rand(-6, 6),
      sway: rand(5, 14), swayPhase: Math.random() * Math.PI * 2, swaySpeed: rand(0.6, 1.4),
      rot: Math.random() * Math.PI, vr: rand(-0.8, 0.8),
      sprite: SPRITES[(Math.random() * SPRITES.length) | 0],
      twinkle: Math.random() * Math.PI * 2, life: 0, burst: !!burst
    });
  }

  function addMeteor() {
    var fromLeft = Math.random() < 0.35;
    var speed = rand(520, 820);
    var angle = fromLeft ? rand(0.35, 0.6) : Math.PI - rand(0.35, 0.6);
    meteors.push({
      x: fromLeft ? rand(-50, W * 0.4) : rand(W * 0.5, W + 50), y: rand(-30, H * 0.35),
      vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
      len: rand(110, 220), life: 0, max: rand(0.9, 1.4)
    });
  }

  function drawSky(t) {
    for (var i = 0; i < sky.length; i++) {
      var s = sky[i];
      var a = reduceMotion ? 0.7 : 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * s.speed + s.phase));
      ctx.fillStyle = s.gold ? "rgba(243,220,170," + a + ")" : "rgba(255,255,255," + a + ")";
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawDrops(dt, t) {
    for (var i = drops.length - 1; i >= 0; i--) {
      var d = drops[i];
      d.life += dt;
      if (d.burst) { d.vy += 90 * dt; d.vx *= 0.985; } // 쏟아진 별은 중력을 받는다
      d.y += d.vy * dt;
      d.x += (d.vx + Math.cos(t * d.swaySpeed + d.swayPhase) * d.sway) * dt;
      d.rot += d.vr * dt;

      var fadeIn = Math.min(1, d.life / 0.6);
      var fadeOut = d.y > H * 0.8 ? Math.max(0, 1 - (d.y - H * 0.8) / (H * 0.2)) : 1;
      var tw = 0.75 + 0.25 * Math.sin(t * 3 + d.twinkle);
      var a = fadeIn * fadeOut * tw;
      if (d.y > H + 40 || a <= 0.001 && d.life > 1 || (d.burst && d.life > 5)) { drops.splice(i, 1); continue; }

      var s = d.size * 2.6;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.translate(d.x, d.y);
      ctx.rotate(d.rot);
      ctx.drawImage(d.sprite, -s / 2, -s / 2, s, s);
      ctx.restore();
    }
  }

  function drawMeteors(dt) {
    for (var i = meteors.length - 1; i >= 0; i--) {
      var m = meteors[i];
      m.life += dt;
      m.x += m.vx * dt;
      m.y += m.vy * dt;
      var p = m.life / m.max;
      if (p >= 1) { meteors.splice(i, 1); continue; }
      var a = p < 0.15 ? p / 0.15 : 1 - (p - 0.15) / 0.85;
      var sp = Math.hypot(m.vx, m.vy);
      var tx = m.x - (m.vx / sp) * m.len, ty = m.y - (m.vy / sp) * m.len;
      var g = ctx.createLinearGradient(m.x, m.y, tx, ty);
      g.addColorStop(0, "rgba(255,250,235," + a + ")");
      g.addColorStop(0.3, "rgba(243,220,170," + a * 0.5 + ")");
      g.addColorStop(1, "rgba(243,220,170,0)");
      ctx.strokeStyle = g;
      ctx.lineWidth = 1.4;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(m.x, m.y);
      ctx.lineTo(tx, ty);
      ctx.stroke();
      ctx.globalAlpha = a;
      ctx.drawImage(SPRITES[2], m.x - 5, m.y - 5, 10, 10);
      ctx.globalAlpha = 1;
    }
  }

  function frame(now) {
    if (!running) return;
    var t = now / 1000;
    var dt = Math.min(0.05, last ? t - last : 0.016);
    last = t;

    ctx.clearRect(0, 0, W, H);
    drawSky(t);

    spawnAcc += dt;
    var every = W < 600 ? 0.3 : 0.17;
    while (spawnAcc > every) {
      spawnAcc -= every;
      if (drops.length < maxDrops()) addDrop(rand(0, W), rand(-40, -10));
    }
    meteorTimer -= dt;
    if (meteorTimer <= 0) { addMeteor(); meteorTimer = rand(2.2, 5.5); }

    drawMeteors(dt);
    drawDrops(dt, t);
    requestAnimationFrame(frame);
  }

  function start() {
    if (running || reduceMotion || !visible) return;
    running = true;
    last = 0;
    requestAnimationFrame(frame);
  }
  function stop() { running = false; }

  function drawStill() {
    ctx.clearRect(0, 0, W, H);
    drawSky(0);
    for (var i = 0; i < 20; i++) {
      var s = rand(6, 14);
      ctx.globalAlpha = rand(0.5, 0.9);
      ctx.drawImage(SPRITES[i % SPRITES.length], rand(0, W) - s / 2, rand(0, H * 0.9) - s / 2, s, s);
    }
    ctx.globalAlpha = 1;
  }

  // 처음부터 화면에 별이 떠 있게 미리 채운다
  function prefill() {
    for (var i = 0; i < maxDrops() * 0.6; i++) {
      addDrop(rand(0, W), rand(0, H * 0.9));
      drops[drops.length - 1].life = 1;
    }
  }

  resize();
  if (reduceMotion) {
    drawStill();
  } else {
    prefill();
    start();
  }

  var resizeTimer;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      resize();
      if (reduceMotion) drawStill();
    }, 150);
  });

  // 화면 밖이면 멈춘다
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      visible ? start() : stop();
    }).observe(hero);
  }
  document.addEventListener("visibilitychange", function () {
    document.hidden ? stop() : start();
  });

  // 누른 자리에서 별이 쏟아진다
  hero.addEventListener("pointerdown", function (e) {
    if (reduceMotion || e.target.closest("a, button")) return;
    var rect = hero.getBoundingClientRect();
    var x = e.clientX - rect.left, y = e.clientY - rect.top;
    for (var i = 0; i < 12; i++) addDrop(x, y, true);
  });
})();
