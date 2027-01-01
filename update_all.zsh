#!/bin/zsh

# Update GitHub repo for Weight Recorder
if [[ "${PWD:t}" == "Weight Recorder" ]]; then

    git ls-files -z -d | xargs -0 git rm
    git commit -m "Delete files from git status"
    git add data/corrina.json data/stephen.json
    git add .
    git commit -m "Update changes"
    git push

fi

# Update GitHub rep for MMAWC Dialler
if [[ "${PWD:t}" == "MMAWC Dialler" ]]; then

    git ls-files -z -d | xargs -0 git rm
    git commit -m "Delete files from git status"
    git add .
    git commit -m "Update changes"
    git push

fi

# Update GitHub repo for Shelly EM Monitor
if [[ "${PWD:t}" == "Shelly EM Monitor" ]]; then

    git ls-files -z -d | xargs -0 git rm
    
    git commit -m "Delete files from git status"
    git add .
    git commit -m "Update changes"
    git push

fi


# Update GitHub repo for DLS
if [[ "${PWD:t}" == "DLS" ]]; then

    git ls-files -z -d | xargs -0 git rm
    
    git commit -m "Delete files from git status"
    git add .
    git commit -m "Update changes"
    git push

fi

