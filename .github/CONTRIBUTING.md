<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileNotice: Part of the Supplemental Materials addons. -->

# Contributing

How to contribute to this addon.

<br/>

## TLDR

-   Standard PR based workflow.

-   For new files add SPDX or  
    license metadata for icons.

-   Open an issue for larger stuff.

<br/>

## Setup

-   Fork & clone the repository.

-   Using [uv], install the dev dependencies:

    ```sh
    uv sync
    ```

-   Link the cloned repository folder  
    to your FreeCAD `/Mod/` directory.

<br/>

## Manifest

-   `index.json` lists each material and model file  
    with its UUID, license, size and SHA-256.

-   After you add or change a file, run:

    ```sh
    python tools/build_index.py
    ```

-   Commit `index.json` with your change.  
    The CI fails if `index.json` is not current.

-   FreeCAD Commons uses the paths in `index.json`.  
    Do not move the `Resources/Materials` or  
    `Resources/Models` folders without an issue first.

<br/>


[uv]: https://docs.astral.sh/uv/
