# Prompting best practices

Use these guidelines for narration sent through the 55AA gateway. For complete
requests you can adapt, see [sample prompts](sample-prompts.md).

## Structure a request

1. Identify the deliverable and audience, such as a video tutorial voice-over
   for first-time users.
2. Write or extract the exact words to speak. Pass those words as `input`.
   Preserve a supplied script verbatim when the user asks for an exact reading.
3. Pick `demo` or `demo-alt` as `voice`. Keep the same selection across clips
   spoken by one narrator.
4. Put delivery directions in `instructions`. State the spoken language,
   style and pacing only when they matter. One or two short sentences usually
   suffice. Omit the field for the voice's default delivery.

## Use a reference voice

Start with a clean 3–10 second authorized recording of one speaker. When
you know the exact words in the clip, provide them as its reference
transcript. When you want to direct the new reading, give one short delivery
instruction instead. Put the new script in `input` and audition a few
sentences before generating the full narration. Reuse the same recording and
mode across clips with the same narrator. [Reference format](speech-api.md#reference-recording)

## Direct the performance

- Use audible directions. “用普通话自然朗读，语速稍慢，句尾稍停。” describes
  an outcome you can listen for.
- Give one primary tone and a reason to change it. For a tutorial, ask for a
  steady reading and a brief pause after each step.
- Keep punctuation that helps phrasing. When editing the script is in scope,
  spell out ambiguous dates, numbers or abbreviations the way they should
  sound. Confirm unfamiliar names or use the pronunciation the user provides.
- For mixed-language scripts, specify how to read important terms. Check a
  short excerpt before synthesizing the whole script.
- Treat pace, emphasis and pauses as guidance. Check the delivered WAV when
  a name, instruction or timing constraint matters.

## Iterate on a short excerpt

1. Choose a few sentences that represent the final recording.
2. Generate a sample and listen for pronunciation, pace and sentence endings.
3. Change one variable. Keep the exact same script and directions for an
   A/B comparison of the two voices. Keep the same voice and script when
   comparing delivery.
4. Once approved, apply the chosen voice and directions to the full script.

## Prepare video narration and captions

1. Split at scene, paragraph or sentence boundaries. Keep each input within
   1,000 characters. Use shorter spoken units when the video needs more
   precise cuts or captions.
2. Generate clips sequentially and keep the text used for each clip alongside
   its WAV. Reuse the same voice and directions for the same narrator.
3. Read the WAV frame counts to place each clip. At 24 kHz, the start time
   is the total number of preceding frames and planned silence frames divided
   by 24,000. The end time also includes the current clip's frames. Convert
   the cumulative times to the video timeline or subtitle format.
4. Use those bounds for scene-level captions. For line-level timing, listen
   for boundaries in a longer clip or divide the script into one clip per
   caption before synthesis. Check timing against the final audio after any
   trimming or added silence.
