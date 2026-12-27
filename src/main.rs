use std::{
    env, fs,
    io::{self, Read},
};
use tinyasr::{Event, Files, Models, Session};
fn main() -> io::Result<()> {
    let lang = env::args().nth(1).expect("language");
    assert!(matches!(lang.as_str(), "ru" | "uk" | "en"));
    let asr = fs::read("en-ru-uk.tzf")?;
    let vad = fs::read("silero_vad.onnx")?;
    let models = Models::load(Files {
        asr: &asr,
        vad: &vad,
    })
    .unwrap();
    let langs = [lang.as_str()];
    let mut session = Session::new(&models, &langs, Default::default());
    let mut audio = Vec::new();
    io::stdin().take(1920001).read_to_end(&mut audio)?;
    assert!(audio.len() <= 1920000 && audio.len() % 2 == 0);
    let mut result = String::new();
    let mut append = |event| {
        if let Event::Commit(words) = event {
            for w in words {
                if !result.is_empty() && !w.join {
                    result.push(' ');
                }
                result.push_str(&w.text);
            }
        }
    };
    for chunk in audio.chunks(3200) {
        let pcm: Vec<f32> = chunk
            .chunks_exact(2)
            .map(|b| i16::from_le_bytes([b[0], b[1]]) as f32 / 32768.)
            .collect();
        for e in session.push(&pcm) {
            append(e);
        }
    }
    for e in session.finish() {
        append(e);
    }
    println!("{}", result.trim());
    Ok(())
}
