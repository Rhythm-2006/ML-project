from pathlib import Path
import json,csv
p=Path('build_guideline_report.py');s=p.read_text(encoding='utf-8-sig')
# Add measured demo evidence to the result section, without claiming a screenshot.
r=next(csv.DictReader(Path('data/cleaned.csv').open(encoding='utf-8-sig')))
actual=next(c['actual'] for c in json.loads(Path('reports/guideline_test_report.json').read_text())['cases'] if c['id']=='T17')
example=f"Demonstration evidence (T05/T17): {r['brand']} {r['variant']}, {r['year']}, {r['km']} km, {r['city']}, {r['fuel']}, {r['transmission']}. The saved model returned {actual.split(';')[0]}. This is a handler-level result, not a new browser screenshot."
s=s.replace("p('Manufacturing year, brand and model are the strongest predictors. Importance indicates model sensitivity, not causality.'),", "p('Manufacturing year, brand and model are the strongest predictors. Importance indicates model sensitivity, not causality.'),p("+repr(example)+"),")
# Correct test-case table sizing to fit page width, especially long ID labels and observations.
s=s.replace("5:[1300,2300,2300,2500,900]", "5:[750,2450,2200,3000,900]")
# No claims about a verified deployment, repository or unknown faculty title.
p.write_text(s,encoding='utf-8')
