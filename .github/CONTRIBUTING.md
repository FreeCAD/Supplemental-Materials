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
    with its UUID, license, size and SHA-256,  
    the SHA-256 of its earlier versions, and for  
    a material its parent and models.

-   Do not commit `index.json` with your change.  
    After a merge to `Latest`, the CI rebuilds it  
    and commits it when it changed.

-   On a pull request the CI only checks that  
    each file can be indexed. To check before  
    you push, run:

    ```sh
    python tools/build_index.py --validate
    ```

-   FreeCAD Commons uses the paths in `index.json`.  
    Do not move the `Resources/Materials` or  
    `Resources/Models` folders without an issue first.

<br/>


[uv]: https://docs.astral.sh/uv/
