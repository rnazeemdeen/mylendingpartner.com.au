<?php
require __DIR__ . '/includes/articles.php';
$a = article_find($_GET['a'] ?? '');
if (!$a) {
  http_response_code(404);
  $title = 'Article not found | My Lending Partner';
  $description = 'This article could not be found.';
  $active = 'resources';
  include __DIR__ . '/includes/header.php';
  echo '<section class="phero"><div class="wrap"><p class="crumb"><a href="./">Home</a> <span style="opacity:.5">/</span> <a href="resources">Resources</a></p><h1>Article not found.</h1><p>It may have moved. <a href="resources" style="color:var(--brass-lt)">See all articles</a>.</p></div></section>';
  include __DIR__ . '/includes/footer.php';
  exit;
}

$e = fn($s) => htmlspecialchars($s, ENT_QUOTES);
$title = $e($a['title']) . ' | My Lending Partner';
$description = $e($a['excerpt']);
$active = 'resources';
// Republished content: point search engines at the Lendd original
$canonical = $a['source'];
if ($a['image']) $ogImage = 'https://www.mylendingpartner.com.au/' . $a['image'];
include __DIR__ . '/includes/header.php';

$related = array_slice(array_values(array_filter(articles_all(), fn($x) => $x['category'] === $a['category'] && $x['slug'] !== $a['slug'])), 0, 3);
?>

<section class="phero">
  <div class="wrap">
    <p class="crumb"><a href="./">Home</a> <span style="opacity:.5">/</span> <a href="resources">Resources</a> <span style="opacity:.5">/</span> <?= $e($a['category']) ?></p>
    <h1 class="article__title"><?= $e($a['title']) ?></h1>
    <p>Originally published by Lendd Group<?= $a['date'] ? ' on ' . article_date($a['date']) : '' ?>.</p>
  </div>
</section>

<section class="section">
  <div class="wrap narrow prose article">
<?php if ($a['image']): ?>
    <img class="article__img" src="<?= $e($a['image']) ?>" alt="" width="1200" height="800">
<?php endif; ?>
    <?= $a['html'] ?>

    <div class="note">This article was originally published by Lendd Group and is republished with permission. <a href="<?= $e($a['source']) ?>" target="_blank" rel="noopener">Read the original</a>. It contains general information only and may not reflect current rates, policies or government schemes. Talk to me about how it applies to you.</div>
  </div>
</section>

<?php if ($related): ?>
<section class="section section--mist">
  <div class="wrap">
    <div class="head"><p class="eyebrow">More on <?= $e(strtolower($a['category'])) ?></p></div>
    <div class="posts">
<?php foreach ($related as $r) echo '      ' . article_card($r) . "\n"; ?>
    </div>
  </div>
</section>
<?php endif; ?>

<section class="band">
  <div class="wrap band__in">
    <h2>Want to know how this applies to you?</h2>
    <a class="btn btn--brass" href="contact">Book a free 15-minute call</a>
  </div>
</section>

<?php include __DIR__ . '/includes/footer.php'; ?>
