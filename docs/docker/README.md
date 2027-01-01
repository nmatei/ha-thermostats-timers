# Trying the integration in Docker

A separate Home Assistant with fake thermostats and a fake calendar. It runs the code of this repository, so nothing has to be released, and no real heating is touched.

Needs Docker running (Docker Desktop on a Mac or Windows). Run the commands from the root of the repository.

## Start

```bash
mkdir -p ~/ha-test
printf 'default_config:\ndemo:\n' > ~/ha-test/configuration.yaml
docker run -d --name ha-test -p 8123:8123 \
  -v ~/ha-test:/config \
  -v "$PWD/custom_components/thermostats_timers:/config/custom_components/thermostats_timers:ro" \
  ghcr.io/home-assistant/home-assistant:stable
```

`demo:` adds the fake devices. `~/ha-test` keeps the account and the settings, also when the container is removed.

## Set up, the first time

1. Open <http://localhost:8123> and create an account. It is local to this copy.
2. In **Settings → System → General**, check the **Unit system**. The temperature steps offered depend on it: 0.1, 0.5 and 1 on °C, only 1 on °F. After changing it, restart the container and set the comfort temperature of the devices already added again: stored temperatures are not converted.
3. In **Settings → Devices & services**, add **Thermostats Timers** with `Calendar 1` or `Calendar 2`.
4. Add devices to it, for example `Hvac` and `HeatPump`. **Reconfigure** opens the same form later.
5. Add the **Thermostats Timers** card to a dashboard.

## After a change

| Changed | Do |
|---|---|
| Python, `translations/`, `services.yaml` | `docker restart ha-test` |
| The card (`card/src/`) | `(cd card && npm run build)`, then `docker restart ha-test` |

Then reload the page without the cache (Cmd+Shift+R, or Ctrl+Shift+R).

Errors are in the log: `docker logs ha-test`.

## Stop and start again

```bash
docker stop ha-test
docker start ha-test
```

In Docker Desktop, use **Containers**, not **Images**: **Run** on an image makes a new container each time, without the port and the folders above. `docker ps -a` lists the containers; remove an extra one with `docker rm -f <name>`.

## Try a pull request

Put its code in a folder of its own, next to the repository. For pull request 3:

```bash
git fetch origin pull/3/head
git worktree add --detach ../ha-tt-pr FETCH_HEAD
```

Read the changes first: the code runs on your computer. Then remove the container (`docker rm -f ha-test`) and run the `docker run` command above from `../ha-tt-pr`.

When done, go back to the repository, then:

```bash
docker rm -f ha-test
git worktree remove ../ha-tt-pr
```

Run `docker run` from the repository to return to its own code.

## Only the card

The look of the card does not need Docker:

```bash
python3 -m http.server 8000
```

Open <http://localhost:8000/card/test/test-page.html?demo>. The parameters it takes are listed in the page's source; `step=0:0.1`, for example, gives the first device a step of 0.1. The forms of the integration are drawn by Home Assistant, so they show only in Docker.

## Remove everything

This deletes the test account and its settings too:

```bash
docker rm -f ha-test
rm -r ~/ha-test
```
