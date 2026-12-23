"""Public store identities. Keep the allowlist independent of local overrides."""
from dataclasses import dataclass

from profiles import properties


@dataclass(frozen=True)
class Project:
    name: str
    modrinth: str
    mr_slug: str
    curseforge: int
    cf_slug: str
    cf_title: str

    @property
    def title(self):
        return "Inv" + self.name.title()

    @property
    def cf_url(self):
        return "https://www.curseforge.com/minecraft/mc-mods/" + self.cf_slug


PROJECTS = {
    "sort": Project("sort", "V38RsqtI", "invsort", 1866991, "invsort", "InvSort"),
    "search": Project("search", "wIOLlhbN", "itemsearch", 1866995, "invsearch-tempest-studios", "InvSearch (Tempest Studios)"),
    "catalogue": Project("catalogue", "rV7fRk8Z", "invcatalogue", 1866996, "invcatalogue", "InvCatalogue"),
}


def check_projects():
    config = properties("gradle.properties")
    for name, project in PROJECTS.items():
        for store in ("modrinth", "curseforge"):
            if config.get(f"{store}_inventory{name}_project_id") != str(getattr(project, store)):
                raise ValueError(f"Unexpected {store} project for {project.title}")
    if config["modrinth_fabric_api_project_id"] != "P7dR8mSH" or config["curseforge_fabric_api_project_id"] != "306612":
        raise ValueError("Unexpected Fabric API project")
    return config
