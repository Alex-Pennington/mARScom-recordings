"""Stage the actual source, simulated link and receiver audio for both Chapter 13 sends."""
import json
import wave
import numpy as np
from scipy.signal import resample_poly


def speech(path):
    with wave.open(str(path)) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(8000,1,2)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')


def add_voice(shots,pcm,take,calls,events):
    """Reuse the Enter/click pairs for listening holds. Preserve both RTP windows."""
    assert len(shots)==31, 'Review the voice take and its key sequence before rendering'
    assert json.loads((take/'voice-t1.json').read_text())['ok']
    assert (take/'sent.c2').stat().st_size==235
    assert len(speech(take/'playback-A.wav'))==18240
    assert np.array_equal(speech(take/'playback-A.wav'),speech(take/'playback-B.wav'))

    def shot(n):return shots[n-1]
    def text(n,title,desc):
        shot(n).update(title=title,desc=desc)
    text(1,'Digital voice','Listen to the source voice, the modem signal and the decoded speech in both directions.')
    for i,k in [(2,'A'),(4,'B')]:
        text(i,'Check the clip size limit',f'Station {k} tries a clip larger than the service allows.')
        text(i+1,'Oversized clip rejected','The 2,059-byte test clip exceeds the 2,048-byte limit. The station blocks it.')
    text(6,'Check the outbox','The outbox is empty. The voice test now uses a 235-byte Codec2 clip.')
    for off,tx,rx in [(0,'A','B'),(12,'B','A')]:
        block=shots[6+off:18+off]
        assert block[6]['rx']==rx and block[4]['keys']==['Click'] and block[-1]['keys']==['Click']
        assert block[3]['keys']==['Enter'] and block[-2]['keys']==['Enter']
        # Keep the chapter duration and both modem cue positions unchanged.
        lengths=[60,75,55,70,105,60,block[6]['frames'],55,65,50,50,105]
        for s,length in zip(block,lengths):s['frames']=length
        text(7+off,'Open Compose',f'Station {tx} prepares a voice clip for station {rx}.')
        text(8+off,'Enter the address',f'The destination is {calls[rx]}, the call sign of station {rx}.')
        text(9+off,'Select the voice clip','Tab moves the focus to Send voice clip.')
        text(10+off,'Prepare the transmission','Enter queues the Codec2 clip and opens the confirmation prompt.')
        text(12+off,'Confirm the send',f'Station {tx} confirms the transmission to station {rx}.')
        text(14+off,'Open the inbox',f'Station {rx} selects the incoming 235-byte voice clip.')
        text(15+off,'Open the received clip','The receiver identifies Codec2 700C speech.')
        text(16+off,'Select Play speech','Tab moves the focus to Play speech.')
        text(17+off,'Start playback',f'Enter starts playback at station {rx}.')
        # Use the last recorded confirmation screen before the operator pressed Y.
        confirm=next(e for e in events if e.get('key')=='y' and e['id'] in shot(11+off)['files'][tx])
        shot(11+off)['files'][tx]=next(e['f'] for e in reversed(events)
            if 'f' in e and e['id']==confirm['id'] and e['ms']<confirm['ms'])
        # Enter triggers the corresponding button click on each kiosk. Show it as one key action.
        shot(10+off)['files']=shot(11+off)['files'].copy()
        shot(17+off)['files']=shot(16+off)['files'].copy()
        for stage,n,title,filename in [(1,11,'Original voice','clip.wav'),(2,13,'Modem signal',rx+'.rtp'),(3,18,'Decoded voice',f'playback-{rx}.wav')]:
            s=shot(n+off)
            if stage!=2:
                for key in ('keys','desc','side'):s.pop(key,None)
                s.update(kind='speech',tag='Source '+tx if stage==1 else 'Playback '+rx)
            s.update(stage=stage,tx=tx,receiver=rx,title=title,source=filename)
    text(31,'Digital voice','Both stations played the message. Each receiver returned all 18,240 samples of the reference decode.')

    pos=0
    for s in shots:
        if s['kind']=='audio':
            assert s['first']==pos, 'Review the captured modem cue alignment'
            s.update(offset=0,samples=s['frames']*1600)
        s['first']=pos
        pos+=s['frames']
        if s['kind']!='speech':continue
        # Resample to 48 kHz and center both voices at a constant gain per stage.
        signal=resample_poly(speech(take/s['source']).astype(float),6,1,window=('kaiser',8.6))
        gain=2.4 if s['stage']==1 else 4.8
        out=np.rint(signal*10**(gain/20))
        offset=int(.49*48000)
        start=s['first']*1600+offset
        assert abs(out).max()<32000 and start+len(out)<pos*1600
        assert not pcm[start:start+len(out)].any()
        pcm[start:start+len(out)]=out[:,None]
        s.update(offset=offset,samples=len(out),gain_db=gain)
    assert pos*1600==len(pcm)
