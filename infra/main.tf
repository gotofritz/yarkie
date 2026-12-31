# This repository's settings, as they were on GitHub when frip wrote this file.
# ./modules/repository has the rules every repository shares, and the default of
# each argument left out here.

module "yarkie" {
  source = "./modules/repository"

  name        = "yarkie"
  description = "Tool to manage YT videos locally. Inspired by yark"

  has_projects = true

  # The checks a pull request waits for, by job name, besides those of the shared
  # workflows, which the module adds. "Python checks" is named until ci-python.yml is on main.
  required_checks = [
    "Python checks",
  ]
}
