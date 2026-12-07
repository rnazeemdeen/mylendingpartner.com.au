<?php
// Articles republished from the Lendd blog (with permission), stored as JSON by
// tools/import_lendd.py. See tools/lendd-articles.txt for the list and order.

function articles_all(): array {
  $list = [];
  foreach (glob(__DIR__ . '/articles/*.json') as $file) {
    $a = json_decode(file_get_contents($file), true);
    if ($a) $list[] = $a;
  }
  usort($list, fn($x, $y) => $x['order'] <=> $y['order']);
  return $list;
}

function article_find(string $slug): ?array {
  if (!preg_match('/^[a-z0-9-]+$/', $slug)) return null;
  $file = __DIR__ . "/articles/$slug.json";
  return is_file($file) ? json_decode(file_get_contents($file), true) : null;
}

function article_date(string $ymd): string {
  return $ymd ? date('j F Y', strtotime($ymd)) : '';
}

// Card used on the Resources page and under each article
function article_card(array $a): string {
  $e = fn($s) => htmlspecialchars($s, ENT_QUOTES);
  $img = $a['image']
    ? '<img class="post__img" src="' . $e($a['image']) . '" alt="" width="1200" height="800" loading="lazy" decoding="async">'
    : '<div class="post__img" aria-hidden="true">My Lending Partner</div>';
  return '<a class="post" href="article?a=' . $e($a['slug']) . '">' . $img
    . '<p class="post__meta">' . $e($a['category']) . '</p>'
    . '<h3>' . $e($a['title']) . '</h3>'
    . '<p>' . $e($a['excerpt']) . '</p></a>';
}
