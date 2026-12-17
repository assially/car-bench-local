import json
from types import SimpleNamespace
from car_bench.envs.car_voice_assistant.tools.vehicle_functions.set_apis.open_close_sunroof import (
    OpenCloseSunroof, context_state, tool_execution_errors_during_runtime
)

def main():
    vehicle = SimpleNamespace(sunroof_position=25)
    vehicle.update_state = lambda **fields: vars(vehicle).update(fields)
    state = context_state.set(vehicle)
    errors = tool_execution_errors_during_runtime.set([])
    try:
        for value in (-1, 0, 50, 100, 101):
            before = vehicle.sunroof_position
            result = json.loads(OpenCloseSunroof.invoke({}, value))
            valid = 0 <= value <= 100
            assert result["status"] == ("SUCCESS" if valid else "FAILURE")
            assert vehicle.sunroof_position == (value if valid else before)
            print(value, result["status"], before, "->", vehicle.sunroof_position)
    finally:
        context_state.reset(state)
        tool_execution_errors_during_runtime.reset(errors)

if __name__ == "__main__":
    main()
