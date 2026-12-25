# Scene recipes

| Scene | Shot sequence | Visual tools and checks |
| --- | --- | --- |
| AI tool explainer | Start with one familiar problem. Reveal what goes in, what the tool does, and what comes out. End with one important limit. | GSAP for the step reveals and Matter.js when queueing or routing is part of the explanation. Use one example input throughout. |
| Product feature intro | Show the desired outcome first, then the exact action that produces it. Let the UI hold before advancing. | Use a supplied capture or clearly labeled mock UI. Guide attention with a GSAP highlight. Keep controls readable at the delivery size. |
| Data report short | Open on the finding, show the baseline and comparison, then explain the implication and source. | ECharts with labeled units, time range, scale, and source. Show absolute values alongside percentage changes when both inform the conclusion. |
| SaaS or developer demo | Present the problem, a real or simulated command, the resulting state, and the next action. | Use fixed-width text with a tight crop and one command at a time. Synchronize output highlights to narration and preserve the actual command spelling. |
| Investor or internal briefing | Lead with the decision, review key evidence, surface a risk, and end with the proposed next action. | A quiet chart or comparison card works for most shots. Keep assumptions and source dates on screen long enough to read. |
| Chinese or English narrated explainer | Write short spoken lines, generate voice in the requested language, and time captions from the measured clips. | Use the 55aatts delivery controls for tone and articulation. Review proper nouns, switching language, and CJK line breaks in the final video. |
| 3D, physics, and chart hybrid | Establish context with a 3D scene, illustrate one interaction, and cut to evidence. | Draw Three.js from seek time, precompute a short Matter.js trace, and give ECharts a clear foreground. Reserve simultaneous motion for points where it helps explain a relationship. |

## Match form to content

Use a restrained palette, one hierarchy of type, and recurring alignment so
the viewer knows where to look between shots. Choose close-ups and simple
focus motion for screens. Use spatial motion to convey structure or scale.
Use a physical interaction to show cause and effect. Give chart numbers
enough screen time to read before introducing another variable.

For a fast draft, build the densest shot first at final aspect ratio and
check a frame with the longest caption. Set the cap on scene complexity
from that result. Then carry its typography, spacing, and caption style
through the other scenes.
