<?php
$title = 'Resources | Guides for Borrowers';
$description = 'Guides on pre-approval, building, fixed versus variable, LMI, self-employed lending, refinancing and investing.';
$active = 'resources';
include __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/articles.php';

$groups = [];
foreach (articles_all() as $a) $groups[$a['category']][] = $a;
?>

<section class="phero">
  <div class="wrap">
    <p class="crumb"><a href="./">Home</a> <span style="opacity:.5">/</span> Resources</p>
    <h1>Guides for the questions I get asked most.</h1>
    <p>A selection of articles from the Lendd Group blog. If something here doesn't answer your question, ask me directly.</p>
  </div>
</section>

<?php $i = 0; foreach ($groups as $category => $articles): ?>
<section class="section<?= $i++ % 2 ? ' section--mist' : '' ?>">
  <div class="wrap">
    <div class="head"><h2><?= htmlspecialchars($category) ?></h2></div>
    <div class="posts">
<?php foreach ($articles as $a) echo '      ' . article_card($a) . "\n"; ?>
    </div>
  </div>
</section>
<?php endforeach; ?>

<section class="band">
  <div class="wrap band__in">
    <h2>Rather just ask someone?</h2>
    <a class="btn btn--brass" href="contact">Book a free 15-minute call</a>
  </div>
</section>

<?php include __DIR__ . '/includes/footer.php'; ?>
