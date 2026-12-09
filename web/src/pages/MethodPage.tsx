export function MethodPage() {
  return (
    <>
      <h2 className="lede">How the comparison is made, and where it can go wrong.</h2>
      <div className="grid-2">
        <div className="prose">
          <h3>The classical side</h3>
          <p>One engine computes both texts from their own constants: revolutions per mahāyuga, civil days,
            apsides, nodes and epicycles. Every constant was checked against Burgess &amp; Whitney (1860) for the
            Sūrya Siddhānta and Clark (1930) for the Āryabhaṭīya. True positions follow each text’s own procedure:
            pulsating epicycles, the 24-sine table, and the Āryabhaṭīya’s different order of corrections for planets.</p>
          <p>Run with Pancanga 3.14’s simplifications, the engine reproduces that program (Yano &amp; Fushimi) to 10⁻⁹° for the Sun, Moon, Mercury, Venus and tithi. Mars, Jupiter and Saturn are not yet checked against an outside implementation.</p>

          <h3>The modern side</h3>
          <p>JPL DE441 through Skyfield: apparent geocentric positions on the true ecliptic of date, with ΔT from the
            Morrison–Stephenson–Hohenkerk model. Sidereal longitudes use the Citrā frame, with Spica at 180°.</p>

          <h3>What is measured</h3>
          <ul>
            <li><strong>Headline:</strong> the Moon − Sun elongation, tithi and tithi end times. These do not depend on the ayanāṃśa.</li>
            <li><strong>Secondary:</strong> nakṣatra, yoga and planetary longitudes, always with the frame named.</li>
            <li><strong>Eclipses:</strong> every full moon from 100 to 2500 CE, tested with the Sūrya Siddhānta’s ch. IV conditions against the NASA catalog.</li>
          </ul>
          <p>The rules were written down before the eclipse results were computed (<code>docs/analysis_protocol.md</code>).</p>
        </div>
        <div className="prose">
          <h3>Limits to keep in mind</h3>
          <ul>
            <li>The daily grid uses 06:00 local mean time. Recomputed at true sunrise for all 911,297 days, each text read at its own sunrise, agreement changes by less than 0.05 points.</li>
            <li>The choice of sidereal frame moves nakṣatra and yoga agreement by up to 14 percentage points. Judged in its own trepidation frame, the Sūrya Siddhānta’s yoga agreement rises from 73% to 81%.</li>
            <li>The Āryabhaṭīya eclipse test borrows the Sūrya Siddhānta’s diameters and lunar inclination.</li>
            <li>Before about 1000 CE, uncertainty in ΔT (up to 140 s at 500 CE) limits timing comparisons to a few minutes.</li>
            <li>The Āryabhaṭīya’s epicycle quadrant convention and Kali weekday still need checking against Shukla &amp; Sarma (1976).</li>
            <li>Fidelity: the engine reproduces Burgess’s own worked example for 1 January 1860, mean places to 1″ and true places of all seven bodies to about 1′.</li>
          </ul>
          <h3>Sources</h3>
          <ul>
            <li>Burgess, E. &amp; Whitney, W. D. (1860). <em>Translation of the Sûrya-Siddhânta</em>. JAOS 6.</li>
            <li>Clark, W. E. (1930). <em>The Āryabhaṭīya of Āryabhaṭa</em>. University of Chicago Press.</li>
            <li>Park, R. S. et al. (2021). The JPL planetary and lunar ephemerides DE440 and DE441. <em>AJ</em> 161, 105.</li>
            <li>Espenak, F. &amp; Meeus, J. (2009). <em>Five Millennium Catalog of Lunar Eclipses</em>. NASA/TP-2009-214173.</li>
            <li>Billard, R. (1971). <em>L’astronomie indienne</em>. EFEO.</li>
            <li>Shah, J. (2015). Medieval eclipse prediction: a parallel bias in Indian and Chinese astronomy. <em>Gaṇita Bhāratī</em> 37.</li>
          </ul>
        </div>
      </div>
    </>
  );
}
