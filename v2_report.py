"""Package an evaluated V2 study separately from the original pilot."""
import json
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from zipfile import ZipFile,ZIP_DEFLATED
from pptx import Presentation
from pptx.util import Inches


def export(folder):
    from deliver import movie
    runs=sorted(folder.glob('*/*/summary.json'),key=lambda p:p.stat().st_mtime)
    file=runs[-1]
    summary=json.loads(file.read_text())
    out=file.parent
    comparison=json.loads((folder/'comparison.json').read_text())
    metrics=summary['means']
    deck=Presentation()
    deck.slide_width,deck.slide_height=Inches(13.33),Inches(7.5)
    with PdfPages(out/'V2.pdf') as pdf:
        def slide(title,note):
            fig=plt.figure(figsize=(13.33,7.5),facecolor='#f6fbfc')
            fig.text(.07,.9,'ROOMPROOF    /    '+folder.name.upper()+'    /    '+str(summary['pairs'])+' PAIRS',color='#006b64',weight='bold')
            fig.text(.07,.78,title,fontsize=25,color='#112e46',weight='bold')
            fig.text(.07,.085,note,fontsize=12,color='#40596a')
            return fig,fig.add_axes([.14,.24,.77,.45])
        def finish(fig):
            path=out/f'figure-{len(deck.slides)}.png'
            pdf.savefig(fig)
            fig.savefig(path,dpi=115)
            deck.slides.add_slide(deck.slide_layouts[6]).shapes.add_picture(str(path),0,0,deck.slide_width,deck.slide_height)
            plt.close(fig)
        fig,ax=slide('Validation decay error across three seeds','Main selection averages validation decay and wet-mix errors relative to their constant predictors.')
        ax.bar(list(comparison),[v['mae'] for v in comparison.values()],color='#006b64')
        ax.axhline(comparison['cnn']['baseline'],label='Constant predictor',ls='--',color='#b75b27')
        ax.legend()
        ax.set_ylabel('Mean absolute error (seconds)')
        finish(fig)
        fig,ax=slide('Learning curves','Average objective by update across available seeds. Changes of loss terms affect scale.')
        for mode in comparison:
            traces=[json.loads(p.read_text()) for p in folder.glob(mode+'-*/history.json')]
            n=min(map(len,traces))
            ax.plot(range(1,n+1),np.mean([[r['loss'] for r in trace[:n]] for trace in traces],0),label=mode)
        ax.legend()
        ax.set(xlabel='Update',ylabel='Training loss')
        finish(fig)
        fig,ax=slide('Caption error by condition','Reference text follows the content donor. The controlled study uses dry speech for synthesis.')
        ax.bar(list(metrics),[v['wer'] for v in metrics.values()],color='#205780')
        ax.tick_params(axis='x',labelrotation=22)
        ax.set_ylabel('Mean utterance WER')
        finish(fig)
        fig,ax=slide('How room changes affect captions','Paired bootstrap intervals resample pairs within each contrast. Repeated speakers can introduce dependence.')
        ax.axis('off')
        for i,(name,(delta,lo,hi)) in enumerate(summary['paired_wer_delta_95'].items()):
            ax.text(0,.9-i*.2,f'{name.upper()}   {100*delta:+.2f} percentage points    (95% interval {100*lo:+.2f} to {100*hi:+.2f})',fontsize=16)
        ax.text(0,.43,f"Room T60 parameter error   {metrics['room']['t60_mae']:.3f} s",fontsize=15)
        if 'measured' in metrics:
            ax.text(0,.28,f"Measured room T60 error   {metrics['measured']['t60_mae']:.3f} s (valid decay fits only)",fontsize=15)
        ax.text(0,.08,'The acoustic check measures the applied filter. Blind room removal remains unverified.',fontsize=13)
        finish(fig)
    deck.save(out/'V2.pptx')
    movie(out,out,out/'trials/000.json')
    with ZipFile(out/'V2_results.zip','w',ZIP_DEFLATED) as archive:
        for p in [file,out/'V2.pdf',out/'V2.pptx',out/'Demo.mp4',folder/'comparison.json',folder/'data.json',
                  *folder.glob('*/history.json'),*out.glob('*.wav'),*out.glob('trials/*.json')]:
            archive.write(p,p.relative_to(folder))
    print(out)


if __name__=='__main__':
    export(Path('runs/v2')/sys.argv[1])
