"""Generate the pilot report, slides, training curves and audiovisual comparison."""
import json
import subprocess
import textwrap
import numpy as np
import soundfile as sf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from pptx import Presentation
from pptx.util import Inches
from report import summarize
from roomproof import root

out = root/'reports'
audio = root/'generated_audio'
ink,blue,teal = '#102436','#1453bc','#007567'
plt.rcParams.update({'font.size':13,'text.color':ink,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#acbec9','xtick.color':ink,'ytick.color':ink})


def page(title,sub,index):
    fig = plt.figure(figsize=(13.33,7.5),facecolor='#f7fafc')
    fig.text(.063,.90,'ROOMPROOF     /     SPEECH ACCESSIBILITY                                     PILOT STUDY     %02d'%index,
             color=teal,weight='bold',fontsize=13)
    fig.text(.06,.775,title,fontsize=29,weight='bold')
    fig.text(.063,.688,sub,fontsize=15)
    return fig


def paragraphs(fig,rows):
    for i,(name,body) in enumerate(rows):
        y=.57-i*.17
        fig.text(.063,y,name,color=blue,weight='bold',fontsize=16)
        fig.text(.26,y,textwrap.fill(body,78),fontsize=14,va='top',linespacing=1.45)


def document():
    data = summarize()
    means = data['means']
    n = data['pairs']
    recon = json.loads((root/'evaluation/reconstruction.json').read_text())
    ppt = Presentation()
    ppt.slide_width,ppt.slide_height = Inches(13.33),Inches(7.5)
    with PdfPages(out/'Technical_Report.pdf') as pdf:
        def finish(fig):
            pdf.savefig(fig)
            path = out/f'page{len(ppt.slides)}.png'
            fig.savefig(path,dpi=130)
            ppt.slides.add_slide(ppt.slide_layouts[6]).shapes.add_picture(str(path),0,0,ppt.slide_width,ppt.slide_height)
            plt.close(fig)
        f = page('How does a room affect captions?',f'{n} LibriSpeech test pairs   /   {4*n} interventions   /   {n} matched controls',1)
        paragraphs(f,[('Question','Can a change in room acoustics expose caption errors while preserving the words and voice?'),
                      ('Speech','Frozen Amphion FACodec V2 provides content and prosody codes and a speaker vector. Swaps omit residual codes.'),
                      ('Acoustics','A four-block CNN estimates decay time and wet mix from 80 log-Mel bands. FFT convolution applies the predicted response.')])
        finish(f)
        f = page('First check the reconstruction','Whisper Small.en compares the words. ECAPA-TDNN compares the voices.',2)
        paragraphs(f,[(f'Clip {i+1}',f'ECAPA cosine {r["speaker_cosine"]:.3f}. Whisper heard “{r["original"]}” before and “{r["reconstructed"]}” after.') for i,r in enumerate(recon)]+[('Interpretation','Transcript differences measure agreement between two ASR outputs. Neither transcript serves as a human reference.')])
        finish(f)
        f = page('Training the room encoder','LibriSpeech dev-clean-2   /   Adam   /   four pairs per update   /   2 s crops',3)
        ax=f.add_axes([.11,.24,.80,.36])
        for mode,c in zip(['full','no_consistency','no_variance'],[blue,teal,'#ce592c']):
            rows=json.loads((root/f'experiments/{mode}.json').read_text())
            ax.plot([r['step'] for r in rows],[r['loss'] for r in rows],label=mode,color=c)
        ax.set(xlabel='Update',ylabel='Training loss')
        ax.legend(ncol=3,fontsize=10)
        f.text(.065,.068,'STFT and Mel losses train reconstruction. The full objective adds consistency and variance terms.',fontsize=13)
        f.savefig(out/'training.png')
        finish(f)
        f = page('Can the model recover decay time?','Test rooms alternate between 0.25 s and 1.50 s. Lower error is better.',4)
        paragraphs(f,[(mode.replace('_',' ').title(),f'Mean T60 error {means[mode]["t60_mae"]:.3f} s. Impulse response NMSE {means[mode]["rir_nmse"]:.3f}. Decay curve error {means[mode]["decay_mae_db"]:.2f} dB.') for mode in ['full','no_consistency','no_variance']])
        finish(f)
        f = page('What changes after each swap?','Means over clips. Wav2Vec2 captions use the intended content transcript as reference.',5)
        modes = ['control','content','speaker','prosody','room']
        table = [[m.title(),f'{means[m]["wer"]:.1%}',*[f'{means[m][k]:.3f}' for k in ['cosine_a','cosine_b']],f'{means[m]["pitch_mae_hz"]:.1f}'] for m in modes]
        ax=f.add_axes([.06,.24,.88,.36])
        ax.axis('off')
        tab=ax.table(cellText=table,colLabels=['Condition','Mean WER','Voice A cosine','Voice B cosine','Pitch MAE (Hz)'],cellLoc='center',bbox=[0,0,1,1])
        for (i,j),cell in tab.get_celld().items():
            cell.set_edgecolor('#e0e9ef')
            if i==0:
                cell.set_facecolor(ink)
                cell.get_text().set_color('white')
        drift=100*(means['room']['wer']-means['control']['wer'])
        f.text(.065,.13,f'Room swap minus control WER = {drift:+.2f} percentage points. Speaker B supplies the donor voice.',fontsize=14)
        finish(f)
        f = page('How much information leaks across factors?','Linear probes use LibriSpeech metadata labels and speaker-disjoint folds.',6)
        probes=data['probe_balanced_accuracy']
        readings=', '.join(f'{k} {v:.1%}' for k,v in probes.items()) if probes else 'Pending completion of all 100 pairs.'
        paragraphs(f,[('Probe scores',readings),('Inputs','Normalized token histograms, FACodec speaker vectors and estimated acoustic parameters. Correlated factors complicate interpretation.'),('Limitations','Short synthetic rooms, a brief training run and residual reverberation limit inference. No real-room generalization or usability claim is supported.')])
        finish(f)
        f = page('What the pilot establishes','The pipeline can measure errors. The room model still needs validation.',7)
        paragraphs(f,[('Finding',f'The full model has {means["full"]["t60_mae"]:.3f} s mean decay error against a 0.15 s goal. Caption changes alone cannot prove successful room transfer.'),
            ('Next experiment','Train on train-clean-100, validate on unseen measured impulse responses and run listening tests before reporting isolated causal effects.'),
            ('Sources','OpenSLR LibriSpeech (CC BY 4.0), Amphion NaturalSpeech 3, SpeechBrain ECAPA VoxCeleb, OpenAI Whisper and Facebook Wav2Vec2 base 960h.')])
        finish(f)
    ppt.save(out/'RoomProof_Round2.pptx')


def movie(out=out,audio=audio,trial=None):
    sample=json.loads((trial or root/'evaluation/trials/000.json').read_text())
    clips=[]
    selected=[r for r in sample['metrics'] if r['mode'] in ('control','content','speaker','prosody','room')]
    for i,row in enumerate(selected):
        mode=row['mode']
        x,rate=sf.read(audio/(mode+'.wav'))
        f=page('No-swap control' if mode=='control' else mode.title()+' swap',
               'LibriSpeech test-clean     /     '+ '  +  '.join(sample['pair']),i+1)
        ax=f.add_axes([.065,.49,.87,.12])
        ax.axis('off')
        ax.plot(np.arange(len(x))/rate,x,color=teal,lw=.55)
        f.text(.065,.39,'REFERENCE',color=blue,weight='bold')
        f.text(.065,.32,row['reference'],fontsize=14)
        f.text(.065,.215,f'WAV2VEC2 CAPTION     /     WER {row["wer"]:.1%}',color=blue,weight='bold')
        f.text(.065,.145,textwrap.fill(row['caption'],85),fontsize=14,va='top')
        frame=out/f'{mode}.png'
        f.savefig(frame,dpi=100)
        plt.close(f)
        clip=out/f'{mode}.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-i',str(frame),'-i',str(audio/(mode+'.wav')),
            '-vf','scale=1280:720,format=yuv420p','-af','apad=pad_dur=1','-t',str(len(x)/rate+1),
            '-threads','2','-preset','veryfast','-c:v','libx264','-c:a','aac',str(clip)],check=True)
        clips.append("file '"+clip.name+"'")
    (out/'clips.txt').write_text('\n'.join(clips))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-i',str(out/'clips.txt'),'-c','copy',str(out/'Demo.mp4')],check=True)


if __name__=='__main__':
    document()
    movie()
