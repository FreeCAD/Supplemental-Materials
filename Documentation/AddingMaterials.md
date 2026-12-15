<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileNotice: Part of the Supplemental Materials addons. -->

# Adding Materials

>   [!IMPORTANT]  
>   Before adding materials to this repository check the source license.
>   Some sources, such as [MatWeb](https://matweb.com/) allow you to use the information for personal use but do not allow redistribution.  
>   → _**DO NOT**_ add materials where the source materials do not allow redistribution.
>   
>   In many cases the source materials are not the original references. For example, some material is based on other materials and may indicate their sources in places like footnotes or other ways. Refer to the originals as they often have more permissive license conditions.

## Adding a new material

* Clone the repository
* The main branch is _**Latest**_, so please create a _**new**_ branch in your local repository
* Add your material
* Before making a final commit, run the provided Python IndexBuilder (command: `python tools/build_index.py`)
* Create a Pull Request to have your changes reviewed and accepted

## Tips for creating a good material

* Be descriptive! Fill in the description fields to the best of your ability
* Quote your references. This will allow users to assess the quality of the data.
* Use the standard models defined by FreeCAD as much as possible. Applications need to know how the data is organized in order to use the information. Non-standard models generally won't be used.
