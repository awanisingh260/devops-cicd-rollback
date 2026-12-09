# CI/CD Pipeline with Automatic Rollback (CSV210)

Git/GitHub + Docker + Jenkins. Every push is built, tested and deployed automatically.
If the new version fails its health check, the previous version is restored.

## Requirements

* Docker Desktop (running) - https://www.docker.com/products/docker-desktop/
* Git - https://git-scm.com/downloads
* A GitHub account

## Step 1: Run the app

Open a terminal in this folder:

&#x20;   docker build -t tasktracker:local .
    docker run --rm tasktracker:local python -m pytest -v -p no:cacheprovider
    docker run --rm -p 5000:5000 tasktracker:local


Open http://localhost:5000 and http://localhost:5000/health. Press Ctrl+C to stop.
(On macOS, if port 5000 is busy, turn off AirPlay Receiver.)

## Step 2: Push to GitHub (several commits)

Create an empty **public** repository named `devops-cicd-rollback` on GitHub, then:

&#x20;   git init -b main
    git add .gitignore .gitattributes .dockerignore requirements.txt app
    git commit -m "Add Student Task Tracker web app"
    git add tests
    git commit -m "Add unit tests"
    git add Dockerfile
    git commit -m "Containerize the application"
    git add scripts
    git commit -m "Add deploy script with health check and rollback"
    git add jenkins Jenkinsfile
    git commit -m "Add Jenkins setup and pipeline"
    git add README.md screenshots report
    git commit -m "Add README and report draft"
    git remote add origin https://github.com/awanisingh260/devops-cicd-rollback.git
    git push -u origin main


## Step 3: Start Jenkins

&#x20;   cd jenkins
    docker compose up -d --build
    docker exec jenkins cat /var/jenkins\_home/secrets/initialAdminPassword


Open http://localhost:8080, paste the password, choose **Install suggested plugins**
and create your admin user.

## Step 4: Create the pipeline job

1. **New Item** > name `tasktracker` > **Pipeline** > OK.
2. Under **Pipeline**, set Definition to **Pipeline script from SCM**.
3. SCM: **Git**. Repository URL: your GitHub repository URL.
4. Branch: `\*/main`. Script Path: `Jenkinsfile`. Save.
5. Click **Build Now**. All stages should turn green.
6. Open http://localhost:5000 and note the version number.

## Step 5: Show automatic build on push

In `app/app.py` change the heading `<h1>Student Task Tracker</h1>` to
`<h1>Student Task Tracker - Updated</h1>`, then:

&#x20;   git commit -am "Update page heading"
    git push


Within about a minute Jenkins starts a build by itself. Refresh the app.

## Step 6: Show automatic rollback

In Jenkins click **Build with Parameters** (it appears after the first build),
tick **SIMULATE\_FAILURE** and build. The build turns red, the console shows
`ROLLBACK COMPLETE`, and http://localhost:5000/health still shows the previous version.

## Step 7: Add evidence

Insert screenshots into `report/CSV210\_Project\_Report.docx`, save copies in `screenshots/`, then:

&#x20;   git add report screenshots
    git commit -m "Add screenshots and final report"
    git push


## Stop everything

&#x20;   docker rm -f tasktracker
    cd jenkins
    docker compose down


## Common problems

|Problem|Fix|
|-|-|
|`Cannot connect to the Docker daemon`|Start Docker Desktop and wait until it is running|
|Port 8080 or 5000 already in use|Close the other program using that port|
|Jenkins cannot fetch the repository|Check the URL, that the repo is public and the branch is `main`|
|No automatic build after a push|Run one build manually first, then wait one minute|

## Project structure

&#x20;   app/                  Flask application
    tests/                Unit tests (pytest)
    scripts/deploy.sh     Deploy, health check, rollback
    jenkins/              Jenkins image and compose file
    Dockerfile            Application image
    Jenkinsfile           Pipeline definition
    report/               Project report
    screenshots/          Evidence


## AI tool disclosure

Claude (by Anthropic) was used to generate the initial source code, pipeline,
configuration, this README and the report draft. Update this note with any changes
you make yourself.

## Security note

Jenkins runs as root with access to the Docker socket. This is for a local lab only.

Automatic CI/CD trigger test.

