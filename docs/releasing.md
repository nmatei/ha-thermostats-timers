# Releasing a version

Pushing a tag `vX.Y.Z` is what publishes a version. Everything after the tag is automatic.

## Before the tag

1. **Pick the number.** `X.Y.Z`: `Z` for fixes, `Y` for new features, `X` when users must change something (a renamed attribute, action or entity).
2. **Set it in four places**; they must be the same:
   - `custom_components/thermostats_timers/manifest.json`
   - `custom_components/thermostats_timers/const.py` (`VERSION`)
   - `card/package.json` and `card/package-lock.json`: `cd card && npm version X.Y.Z --no-git-tag-version` sets both
3. **If the card's look changed**, remake the README's pictures with `card/test/record-demo.mjs`.
4. **Check and build:**

   ```sh
   scripts/format --check
   .venv/bin/pytest
   cd card && npm run typecheck && npm test && npm run build
   ```

5. **Commit, push to `master`, and wait** until the *Test* and *Validate* workflows are green. The release workflow does not run them.

## The tag

```sh
git tag vX.Y.Z
git push origin vX.Y.Z
```

`.github/workflows/release.yml` then:

1. stops if the tag is not the version in `manifest.json`;
2. zips the content of `custom_components/thermostats_timers/` as `thermostats_timers.zip`;
3. creates the GitHub release with that file and notes generated from the commits.

## After the tag

- Check the [release](https://github.com/nmatei/ha-thermostats-timers/releases): it must have `thermostats_timers.zip` attached. The Marketplace installs that file (`zip_release` in `hacs.json`), so without it nobody can install the version.
- Edit the generated notes if users need to know more, above all what they must change.
- Home Assistant shows the update to those who have the integration once the Marketplace next checks the repository. They install it and restart.
- The *Downloads* badge counts downloads of the zip, over all versions.

## If something goes wrong

- **The workflow failed before creating the release** (for example the version does not match): delete the tag, fix, tag again.

  ```sh
  git push origin :refs/tags/vX.Y.Z
  git tag -d vX.Y.Z
  ```

- **The published version is broken:** publish a fix as the next `Z`. Do not move a published tag; those who installed it would not get the change.

## Being listed in the Marketplace

Anyone can install the integration from its link without this. To be found by search, it must be added once to the default list:

1. There is at least one release, and *Validate* passes.
2. From the owner's own account (`nmatei`), fork [`hacs/default`](https://github.com/hacs/default) and make a branch from `master`.
3. Add `nmatei/ha-thermostats-timers` to the file `integration`, in alphabetical order.
4. Open a pull request and fill in its whole template.

A person reviews it, and [HACS says](https://hacs.xyz/docs/publish/include) that this takes months. Later versions need no pull request.
