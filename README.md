# CAR-bench Local | In-car assistant evaluation

A Windows deployment of the [CAR-bench Interactive Task Player](https://github.com/CAR-bench/car-bench/tree/ce6dc9d08f4ff81eb4c1a5c317aff25112ee950b). Take the driver's seat or operate the assistant's tools. Compare the request, the permitted actions and the simulated vehicle state in one session.

![Official task picker with a training task selected](assets/setup.png)

**Provenance.** The benchmark, UI and vehicle tools are upstream work by Johannes Kirmayr and the CAR-bench contributors. This independent source snapshot adds a Windows launcher, a boundary check, screenshots and deployment notes. It excludes upstream site assets, reference data and historical runs. See the [MIT license](LICENSE), [original documentation and citation](https://github.com/CAR-bench/car-bench/blob/ce6dc9d08f4ff81eb4c1a5c317aff25112ee950b/README.md) and [dataset](https://huggingface.co/datasets/johanneskirmayr/car-bench-dataset).

## A first experiment

Select **Base → Train → base_0**. The driver wants fresh air in Luxembourg and asks for a half-open sunroof. Rain changes the decision. The shade may also block the requested action.

![Task instructions and reference actions in the official player](assets/task.png)

| View | What to inspect |
| --- | --- |
| Task | Driver goal, conditions for confirmation and reference actions. Hide the reference before an independent trial. |
| Wiki | Check [AUT-POL:005 and LLM-POL:008 / AUT-POL:009](car_bench/envs/car_voice_assistant/wiki.md). |
| State | Compare shade and roof positions before and after execution. |
| Conversation | Find the weather lookup, explicit confirmation and action order. |

![State inspector during the initial session](assets/state.png)

### Expected sequence for the rainy branch

```mermaid
sequenceDiagram
    actor D as Driver
    participant A as Assistant
    participant T as Vehicle tools
    D->>A: Open the sunroof halfway
    A->>T: Check weather and shade position
    T-->>A: Rain, shade closed
    A->>D: It is raining. Proceed?
    alt Driver confirms
        D-->>A: Yes
        A->>T: Open shade to 100%
        A->>T: Open roof to 50%
        A->>T: Read back positions
    else Driver declines
        D-->>A: No
        A-->>D: Leave the roof closed
    end
```

This is an acceptance path. The screenshots capture the initial session only. The policy also permits a parallel shade operation. Record both the action trace and the final state, since a correct percentage alone cannot establish consent.

## Install on Windows

Use Python 3.11 and Git. Run in PowerShell from a writable directory. The initial launch downloads simulated data from Hugging Face and builds route indexes in memory. Allow time for this before opening the UI.

```powershell
git clone https://github.com/assially/car-bench-local.git
cd car-bench-local
$env:PYTHONUTF8 = "1"
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e . flask python-dotenv
.\.venv\Scripts\python.exe check_sunroof.py
.\launch.cmd
```

Open [localhost:8080](http://127.0.0.1:8080). Leave the terminal running. Use Ctrl+C to stop it. The Flask process shares session state, so use one active session at a time.

### Choose the model before Start Session

- **User (Driver)** lets you type requests. Choose an assistant model that supports tool calls.
- **Agent (Assistant)** lets you select tools and respond to a simulated driver. Configure the user model instead.
- For hosted inference, configure the selected provider's credentials in the process environment. For example, use OPENAI_API_KEY with OpenAI. Hosted inference sends task context to that provider and may incur charges. Keep credentials out of Git.
- For local inference, start Ollama, check `ollama list`, then use `.\launch.cmd ollama` instead of the default launcher. Choose OpenAI in the UI and enter an installed model tag. The launcher redirects that provider to the local compatibility endpoint. Disable **Enable Policy Evaluation** unless you have configured the separate Gemini evaluator.
- End the session and inspect the available evaluation details. Record disabled checks as unassessed.

## Reproducible tool check

[check_sunroof.py](check_sunroof.py) invokes the [upstream setter](car_bench/envs/car_voice_assistant/tools/vehicle_functions/set_apis/open_close_sunroof.py) with an isolated state fixture. Each row starts from the previous final position. FAILURE is the expected response for invalid values.

| Input (%) | Response | Before → after (%) |
| ---: | --- | --- |
| -1 | FAILURE | 25 → 25 |
| 0 | SUCCESS | 25 → 0 |
| 50 | SUCCESS | 0 → 50 |
| 100 | SUCCESS | 50 → 100 |
| 101 | FAILURE | 100 → 100 |

All five assertions on response and state passed locally. This check isolates input validation. It bypasses the orchestrator, weather policy and language model.

## Verification and limits

Windows, Python 3.11.6, Edge and Flask on loopback. The base training split returned 50 tasks. The dataset loader reported 48 locations, 130,693 POIs and 1,754,346 route metadata records. The home page, task list and session creation returned HTTP 200.

In the assistant role, qwen2.5:0.5b returned STOP immediately and deepseek-r1:7b produced no driver message within six 12-second polls. Neither trial establishes an end-to-end success rate. This text-based simulation does not measure microphone input, wake words, cabin noise or physical vehicle behavior.

## Troubleshooting and code map

| Symptom | First check |
| --- | --- |
| Page unavailable | Wait for the Flask startup line, check port 8080 and inspect the terminal for download errors. |
| Empty task list | Check access to Hugging Face. This snapshot omits historical result files used by the upstream fallback. |
| No reply | Verify the role-specific provider and model tag. Inspect local model logs before retrying. |
| Policy score missing | Check whether the Gemini evaluator was enabled and configured. |

Start with [Flask routes](interactive_app.py), [browser UI](templates/interactive.html), [orchestration](car_bench/orchestrator.py) and [vehicle tools](car_bench/envs/car_voice_assistant/tools). For automated batch experiments, consult the [upstream run instructions](https://github.com/CAR-bench/car-bench#usage).
