import msgpack
import os

# ----------------------------
input_file = "../new_format_motions/quad3d_v0/quad3d_v0.bin.im.bin.sp1.bin.ca.bin.msgpack"
output_file = "quad3d_v0_truncated.msgpack"
# User-specified N
N = 6  # number of states to keep

# Load original msgpack
with open(input_file, "rb") as f:
    data = msgpack.unpackb(f.read(), raw=False)

truncated_data = []

for i, traj in enumerate(data["data"]):
    states = traj["states"][:N]       # first N states
    actions = traj["actions"][:N-1]   # first N-1 actions

    truncated_data.append({
        "states": states,
        "actions": actions
    })

    print(f"Trajectory {i} truncated: {len(states)} states, {len(actions)} actions")

# Save all truncated trajectories in the same format
final_data = {"data": truncated_data}

with open(output_file, "wb") as f_out:
    f_out.write(msgpack.packb(final_data, use_bin_type=True))

print(f"All truncated trajectories saved in {output_file}")