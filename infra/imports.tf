# What the repository already had on GitHub, adopted into Terraform's state by
# the first apply. After that, these blocks do nothing and can go.

import {
  to = module.yarkie.github_repository.this
  id = "yarkie"
}

import {
  to = module.yarkie.github_branch_default.this
  id = "yarkie"
}

import {
  to = module.yarkie.github_repository_ruleset.default_branch
  id = "yarkie:11659076"
}
