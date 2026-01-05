self.addEventListener('install', function(event) {
  console.log('Service Worker installed');
});

self.addEventListener('fetch', function(event) {
  // Можно добавить кеширование файлов, если нужно оффлайн
});
