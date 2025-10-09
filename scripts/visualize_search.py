import matplotlib.pyplot as plt
import yaml
import subprocess 
import pathlib
import argparse
from matplotlib.patches import Rectangle
import matplotlib.cm as cm

def plot_expanded_trajs(filename_env, filename_trajs, filename_result=None, filename_video=None):
    with open(filename_env) as env_file:
        env = yaml.safe_load(env_file)

    fig = plt.figure()
    ax = fig.add_subplot(111, aspect="equal")
    ax.set_xlim(env["environment"]["min"][0], env["environment"]["max"][0])
    ax.set_ylim(env["environment"]["min"][1], env["environment"]["max"][1])

    # Draw obstacles
    for obs in env["environment"].get("obstacles", []):
        if obs["type"] == "box":
            center = obs["center"]
            size = obs["size"]
            bottom_left = [center[0] - size[0] / 2, center[1] - size[1] / 2]
            rect = Rectangle(bottom_left, size[0], size[1], color="black", alpha=0.5)
            ax.add_patch(rect)

    plt.tick_params(top=False, bottom=False, left=False, right=False,
                    labelleft=False, labelbottom=False)
    plt.axis("off")
    fig.tight_layout()

    # Read trajectories
    with open(filename_trajs) as motions_file:
        motions = yaml.safe_load(motions_file)
    trajs = motions["trajs"]
    N = len(trajs)

    # Folder for saving frames
    folder = "../results/plot/"
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True)
    fps = 24

    # Colors per robot
    cmap = cm.get_cmap("tab10", N)
    colors = [cmap(i) for i in range(N)]

    # Plot all expanded trajectories
    for i in range(N):
        states = trajs[i]["states"]
        X = [s[0] for s in states]
        Y = [s[1] for s in states]
        ax.plot(X, Y, color=colors[i], alpha=0.3)
        print("saving ", i)
        plt.savefig(f"{folder}/fig_{i}.png")

    # Draw start and goal positions from env file
    if "robots" in env:
        for i, robot in enumerate(env["robots"]):
            color = colors[i % N]
            start = robot["start"][:2]  # only x, y
            goal = robot["goal"][:2]    # only x, y
            ax.scatter(start[0], start[1], color=color, marker="o",
                       s=50, edgecolor="k", zorder=5)
            ax.scatter(goal[0], goal[1], color=color, marker="*",
                       s=80, edgecolor="k", zorder=5)

    # Optional final solution
    if filename_result is not None:
        with open(filename_result, "r") as f:
            data_sol = yaml.safe_load(f)
        result = data_sol["result"][1]
        x_sol = [s[0] for s in result["states"]]
        y_sol = [s[1] for s in result["states"]]
        ax.plot(x_sol, y_sol, color="orange", lw=2.5)

    plt.savefig(f"{folder}/fig_{N}.png")

    # Make video if requested
    if filename_video is not None:
        subprocess.call([
            "ffmpeg", "-y", "-r", str(fps),
            "-i", f"{folder}/fig_%d.png",
            "-vcodec", "mpeg4", "-qscale", "5", "-r", str(fps),
            f"{folder}/{filename_video}"
        ])

def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("env", help="input file containing map")
  parser.add_argument("--trajs", help="file with expanded trajectories during the search")
  parser.add_argument("--result", help="file with the final solution")
  parser.add_argument("--video", help="output file for video")
  args = parser.parse_args()

  plot_expanded_trajs(args.env, args.trajs, args.result, args.video)

if __name__ == "__main__":
  main()