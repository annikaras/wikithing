#!/usr/bin/env python3
"""Make a tiny Kiwix-style ZIM for testing build_corpus.py (sample text only)."""
import sys
from libzim.writer import Creator, Item, StringProvider, Hint

ARTICLES = {
"Lighthouse": """
<p>A <b>lighthouse</b> is a tower built to give off light so that ships can find their way near dangerous coasts, reefs and harbour entrances.<sup class="reference">[1]</sup> Each one has its own pattern of flashes, called a <i>characteristic</i>, so sailors can tell them apart at night.</p>
<table class="infobox"><tr><td>Height</td><td>varies</td></tr></table>
<h2>History</h2>
<p>Early lighthouses were simply fires lit on hilltops, much like the <a href="./Aurora">aurora</a> lights a northern sky. Some stood on roads paved with <a href="Cobblestone#Use">cobblestones</a>. The Pharos of Alexandria, finished around 280 BC, was one of the tallest buildings of the ancient world and stood for many centuries before earthquakes brought it down.</p>
<h2>Lenses</h2>
<p>In the 1820s the French engineer Augustin Fresnel designed a lens made of rings of glass prisms. It bent much more light into a single beam than a normal lens of the same size, and it was much lighter. Fresnel lenses let a small lamp be seen more than 30 kilometres away.</p>
<ul><li>First-order lenses are the largest, used on major coasts.</li><li>Sixth-order lenses are the smallest, used in harbours.</li></ul>
<h2>Keepers</h2>
<p>For most of their history lighthouses were run by keepers, who lived on site, trimmed the wicks, wound the clockwork that turned the lens and kept the glass clean. Almost all lighthouses are now automatic.</p>
<h2>References</h2><ol class="references"><li>Some book, 1999.</li></ol>
""",
"Tardigrade": """
<p><b>Tardigrades</b>, also called <i>water bears</i>, are tiny animals with eight legs. Most are less than half a millimetre long. They live almost everywhere: in moss (see <a href="./Moss">moss</a>), near <a href="./Lighthouse">lighthouses</a>, in soil, on the sea floor and in hot springs.</p>
<div class="thumb"><img src="x.jpg"/><div>A tardigrade</div></div>
<h2>Survival</h2>
<p>When their home dries out, many tardigrades pull in their legs, lose most of the water in their bodies and curl into a dry ball called a <i>tun</i>. In this state their metabolism nearly stops. A tun can survive freezing, heating, very high pressure and strong radiation, and can come back to life when water returns.</p>
<p>In 2007 tardigrades were carried into low Earth orbit and exposed to open space. Some of them survived and later laid eggs.</p>
<h2>Body</h2>
<p>A tardigrade has a short, plump body with four pairs of stubby legs ending in claws. It feeds by piercing plant cells, algae or small animals with a pair of sharp stylets and sucking out the contents.</p>
<h2>See also</h2><ul><li>Rotifer</li></ul>
""",
"Paper crane": """
<p>The <b>paper crane</b> is one of the best known models in <i>origami</i>, the Japanese art of folding paper. It is folded from a single square sheet without cutting or glue.</p>
<h2>Meaning</h2>
<p>In Japan the crane is a symbol of long life and good fortune. An old tradition says that a person who folds one thousand cranes, a set called <i>senbazuru</i>, will be granted a wish. Strings of a thousand cranes are often given at weddings or to people who are ill.</p>
<blockquote>Fold a thousand, and the wish is yours.</blockquote>
<h2>Folding</h2>
<p>The crane starts from a shape folders call the bird base. The two lower flaps are thinned and folded up to make the neck and tail, one tip is folded down to make the head, and the wings are spread apart. Pulling gently on the tail of some versions makes the wings flap.</p>
<h2>Other websites</h2><ul><li>example.org</li></ul>
""",
"Aurora": """
<p>An <b>aurora</b> is a display of moving coloured light in the night sky, seen mostly near the Arctic and Antarctic. In the north it is called the <i>aurora borealis</i> or northern lights, and in the south the <i>aurora australis</i>.</p>
<h2>Cause</h2>
<p>The Sun gives off a steady stream of charged particles called the solar wind. Earth's magnetic field steers some of these particles toward the poles. When they crash into gases high in the atmosphere, the gases glow, much like the gas in a neon sign.</p>
<h3>Colours</h3>
<p>Oxygen about 100 kilometres up gives the common green glow. Oxygen higher up can give a deep red, and nitrogen adds blue and purple at the lower edge of the curtains.</p>
<h2>When to see it</h2>
<p>Auroras are strongest after large eruptions on the Sun. During very strong storms they can be seen much farther from the poles than usual, sometimes as far south as Mexico or Italy.</p>
""",
"Cobblestone": """
<p><b>Cobblestones</b> are rounded stones once used to pave streets. Builders (who also fed <a href="./Water_bear">water bears</a>, a joke) set them in sand or mortar, <a href="https://example.org">external</a>, close together, to make a hard surface that horses could grip.</p>
<h2>Use</h2>
<p>Before modern road surfaces, cobbled streets were common in European and American towns because the stones were cheap, could be gathered from riverbeds and lasted a long time. Many old towns still keep cobbled streets for their historic look.</p>
<p>People often call square-cut granite blocks cobblestones too, though the correct name for those is <i>setts</i>. Setts give a flatter surface and were laid in neat rows or fan shapes.</p>
<h2>Problems</h2>
<p>Cobbled streets are noisy under wheels, bumpy for bicycles, and hard to walk on in heels. Some cities have replaced them with smoother stone while keeping the old pattern.</p>
""",
"Mercury (disambiguation)": "<p>Mercury may refer to:</p><ul><li>Mercury (planet)</li><li>Mercury (element)</li></ul>",
"Tiny stub": "<p>Too short.</p>",
}

class Page(Item):
    def __init__(s, title, body):
        s.t, s.b = title, body
    def get_path(s): return s.t.replace(" ", "_")
    def get_title(s): return s.t
    def get_mimetype(s): return "text/html"
    def get_contentprovider(s):
        doc = f'<html><head><title>{s.t}</title></head><body><h1>{s.t}</h1>{s.b}</body></html>'
        return StringProvider(doc)
    def get_hints(s): return {Hint.FRONT_ARTICLE: True}

out = sys.argv[1] if len(sys.argv) > 1 else "test.zim"
with Creator(out).config_indexing(False, "eng") as c:
    c.set_mainpath("Lighthouse")
    for k, v in {"Title": "Sample Wikipedia (test)", "Language": "eng", "Date": "2026-12-17",
                 "Creator": "test", "Publisher": "test", "Description": "test", "Name": "test"}.items():
        c.add_metadata(k, v)
    for t, b in ARTICLES.items():
        c.add_item(Page(t, b))
    c.add_redirection("Water_bear", "Water bear", "Tardigrade", {Hint.FRONT_ARTICLE: True})
print("wrote", out)
