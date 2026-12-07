// مسودة service worker محلية — دورة تطوير ثانية في حلقة 2026-11-30_0259 (مشتقة من قائمة ملفات المصدر الحقيقي، لم تُختبر بالتشغيل)
// المشروع: orbit-hopper-ar | الكاش: orbit-hopper-ar-v2 | CORE من لقطة المصدر الحقيقي (sources/orbit-hopper-ar/) فقط
const CACHE = 'orbit-hopper-ar-v7';
const PREFIX = 'orbit-hopper-ar-';
function isOwnCache(k) { return k.startsWith(PREFIX) && k !== CACHE; }
const CORE = ['./', './index.html', './icon-192.png', './icon-512.png', './icon-maskable-512.png', './icon.svg', './install.js', './manifest.json'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE))); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter(isOwnCache).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', (e) => { e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request).catch(() => caches.match('./index.html')))); });
// offline fallback: عند فشل الشبكة يُقدَّم index.html من الكاش إن وُجد (offline)
