import json, re
import numpy as np
from pathlib import Path

def compute_block_limits(parent_dir=None, key_order=None):

    # Determine dialogue type
    dialogue_type = "".join(word[0] for word in parent_dir.name.split("_"))

    aew_start_time_pattern = r"aew_start_in_seconds\s*=\s*np\.float32\(([\d.]+)\)"

    aew_duration_time_pattern = r"aew_duration_in_seconds\s*=\s*np\.float32\(([\d.]+)\)"

    LIVE_CALL_BLOCK_SIZE = 2400

    LIVE_CALL_SAMPLE_RATE = 48_000

    aew_det_block_ends = {}

    for file_path in parent_dir.rglob("*.py"):

        if file_path.name == Path(__file__).name:
            continue

        aew_start_block_count = 0

        aew_duration_block_count = 0

        file_dir_name = file_path.parent.name

        parent_dir_name = file_path.parent.parent.name

        content = file_path.read_text(encoding="utf-8")

        aew_start_time_match = re.search(aew_start_time_pattern, content)

        aew_duration_time_match = re.search(aew_duration_time_pattern, content)

        if aew_start_time_match:

            aew_start_in_seconds = np.float32(aew_start_time_match.group(1))

            aew_start_sample_count = int(aew_start_in_seconds * LIVE_CALL_SAMPLE_RATE)

            aew_start_block_count = int(aew_start_sample_count / LIVE_CALL_BLOCK_SIZE)

            # print(f" aew_start_block_count = {aew_start_block_count}")

        else:

            pass

        if aew_duration_time_match:

            aew_duration_in_seconds = np.float32(aew_duration_time_match.group(1))

            aew_duration_sample_count = int(aew_duration_in_seconds * LIVE_CALL_SAMPLE_RATE)

            aew_duration_block_count = int(aew_duration_sample_count / LIVE_CALL_BLOCK_SIZE)

            # print(f" aew_duration_block_count = {aew_duration_block_count}")

        else:

            pass

        # Compute the maximum block count by which the aew should have been
        # heard in the live call audio
        aew_end_block_num_max = aew_start_block_count + aew_duration_block_count * 2

        if parent_dir_name not in aew_det_block_ends:

            aew_det_block_ends[parent_dir_name] = {file_dir_name: aew_end_block_num_max}

        else:

            aew_det_block_ends[parent_dir_name][file_dir_name] = aew_end_block_num_max

    return aew_det_block_ends, dialogue_type

def save_aligned_json(json_data, json_file):

    key_width = max(
        len(json.dumps(key))
        for values in json_data.values()
        for key in values
    )

    value_width = max(
        len(str(value))
        for values in json_data.values()
        for value in values.values()
    )

    with open(json_file, "w") as f:
        f.write("{\n")

        groups = list(json_data.items())

        for i, (group_name, values) in enumerate(groups):

            f.write(f'    {json.dumps(group_name)}: {{\n')

            items = list(values.items())

            for j, (key, value) in enumerate(items):

                comma = "," if j < len(items) - 1 else ""

                f.write(
                    f"        {json.dumps(key):<{key_width}} : "
                    f"{value:>{value_width}}{comma}\n"
                )

            comma = "," if i < len(groups) - 1 else ""

            f.write(f"    }}{comma}\n")

        f.write("}\n")

    return
