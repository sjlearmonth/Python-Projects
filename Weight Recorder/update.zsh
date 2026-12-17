git ls-files -z -d | xargs -0 git rm
git commit -m "Delete files from git status"
git add data/corrina.json data/stephen.json
git add .
git commit -m "Update changes"
git push

