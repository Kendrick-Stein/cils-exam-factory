"""PDF-only pointer, late mixed-language table, and exact long URI regression."""
import tempfile
import unittest
from pathlib import Path
import pymupdf as fitz
import yaml
from build_site import MuPdfPrinter, render_fonti, Paper
from test_build_site import make_fixture

class LicensedAppendixTest(unittest.TestCase):
    def test_long_uri_and_mixed_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            papers, _ = make_fixture(root)
            source = papers/'2000-01-01/FX/answers.md'
            mp = source.with_name('manifest.yaml')
            m = yaml.safe_load(mp.read_text())
            url = 'https://example.com/' + 'x'*127 + '?contentId=NVT270665'
            record = dict(m['sources'][0], url=url, attribution='Example author', published='2000-01-01', license='CC BY 4.0', license_url='https://creativecommons.org/licenses/by/4.0/', license_evidence='https://example.com/license')
            m['sources']=[record]
            m['pdf_source_appendix']=True
            mp.write_text(yaml.safe_dump(m,allow_unicode=True))
            source.write_text('# Chiavi fixture\n\n'+'\n\n'.join(f'Paragrafo {i}: La spiegazione è così. 中文解释：这是测试。' for i in range(24))+'\n\n| Item | Risposta |\n| --- | --- |\n'+''.join(f'| L3.{i} | 答案说明：最后一行测试 {i} |\n' for i in range(1,9))+'\nFine della tabella.\n\n*Fonti dei testi: elencate nel manifest della sessione.*\n')
            pdf=root/'test.pdf'
            MuPdfPrinter().render(root/'test.html',pdf,[source,mp])
            with fitz.open(pdf) as doc:
                actual=''.join(p.get_text() for p in doc)
                self.assertTrue(all(actual.count(f'L3.{i}')==1 for i in range(1,9)))
                self.assertIn('Fine della tabella.', actual)
                self.assertEqual(sorted(l['uri'] for l in doc[-1].get_links()), sorted(record[k] for k in ('url','license_url','license_evidence')))
                self.assertIn('Fonti, licenze e attribuzioni',doc[-1].get_text())
            self.assertIn(url,render_fonti(Paper('2000-01-01','FX',source.parent,m)))
