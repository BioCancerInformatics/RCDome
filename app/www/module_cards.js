/* RCDome - single source of truth for module cards.
 * Both the Home landing page and the Explore RCDome page render their
 * module cards from this one definition, so titles, descriptions, order,
 * visibility and navigation targets can never drift apart.
 *
 * Each entry:
 *   nav     - prefix matched against the tab's visible text (data-toggle=tab)
 *   h       - card heading HTML
 *   d       - card description HTML
 *   contact - (optional) true for the Contact card (opens the dropdown)
 */
var RCDOME_MODULES = [
  { nav: 'Explore RCDome',         h: 'Explore RCD<span style="color:#FF9800;">ome</span>',       d: 'Guided tour of the atlas and its evidence layers.' },
  { nav: 'Operational Definitions',h: 'Operational Definitions',                                  d: 'The 53 canonicalized RCD-related entities with adjudicated definitions.' },
  { nav: 'Compare Definitions',    h: 'Compare Definitions',                                      d: 'Side-by-side comparison of 2\u20134 entities.' },
  { nav: 'RCD Entities',           h: 'RCD Entities',                                             d: 'The 53 entities with figures, references and summaries.' },
  { nav: 'Gene Catalog',           h: 'Gene Catalog',                                             d: '22,473 gene\u2013RCD associations with full provenance.' },
  { nav: 'Discrepancy Radar',      h: 'Discrepancy Radar',                                        d: 'The 7,905 classifier-disagreement hotspots, with GPT arbitration and human adjudication.' },
  { nav: 'Discovery Timeline',     h: 'Discovery Timeline',                                       d: 'The 53 entities by founding year, 1859 to 2025, one lane per ontological level.' },
  { nav: 'RCDome Board',           h: 'RCD<span style="color:#FF9800;">ome</span> Board',        d: 'Governed DeepSeek synthesis of any entity or gene.' },
  { nav: 'Network',                h: 'Network',                                                  d: 'The death core and its regulatory network.' },
  { nav: '3D RCDome',              h: '3D RCD<span style="color:#FF9800;">ome</span>',           d: 'A rotatable 3D sphere of the 53 entities and their gene constellations.' },
  { nav: 'Multimedia',             h: 'Multimedia',                                               d: 'Video and audio presentations of RCDome.' },
  { nav: 'Infographics',           h: 'Infographics',                                             d: 'The Regulated Cell Death Atlas overview.' },
  { nav: 'Data & Downloads',       h: 'Data &amp; Downloads',                                     d: 'Dataset S1 matrix, decoder, and Zenodo archive for reuse.' },
  { nav: 'Cite RCDome',            h: 'Cite RCD<span style="color:#FF9800;">ome</span>',         d: 'References for citing the manuscript, software, and dataset.' },
  { nav: 'About',                  h: 'About',                                                    d: 'Who built RCDome, related platforms, data provenance.' },
  { nav: 'Contact',                h: 'Contact',                                                  d: 'Contact the developers.', contact: true }
];

function renderRCDomeModules(containerSelector, cardClass) {
  var container = document.querySelector(containerSelector);
  if (!container) return;

  var html = '';
  for (var i = 0; i < RCDOME_MODULES.length; i++) {
    var m = RCDOME_MODULES[i];
    html += '<a class="' + cardClass + '" href="#" data-mod="' + i + '"><h3>' + m.h + '</h3><p>' + m.d + '</p></a>';
  }
  container.innerHTML = html;

  container.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-mod]') : null;
    if (!a) return;
    e.preventDefault();
    var m = RCDOME_MODULES[parseInt(a.getAttribute('data-mod'), 10)];
    if (!m) return;

    if (m.contact) {
      var c = window.parent.document.querySelector('a[data-value=Contact]');
      if (c) {
        var dd = c.closest('.dropdown');
        if (dd) dd.classList.add('open');
        c.click();
      }
      return;
    }

    var links = window.parent.document.querySelectorAll('a[data-toggle=tab]');
    for (var j = 0; j < links.length; j++) {
      if (links[j].textContent.replace(/\s+/g, ' ').trim().indexOf(m.nav) === 0) {
        links[j].click();
        return;
      }
    }
  });
}
