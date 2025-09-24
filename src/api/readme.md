# Docker deployment steps
1. Add remote docker context (server) `docker context create greenroad --docker "host=ssh://<server ip or domain>"`
2. Add conf.json to remote server. Default location is `/home/ubuntu/greenroad/conf.json` (can be changed in the docker-compose.yml file)
```json
{
    "database": {
        "host": "",
        "db": "",
        "user": "",
        "password": "",
        "application_name": "greenroad"
    },
    "api": {
        "hashIdSalt": ""
    }
}
```
3. Add [log config](https://docs.python.org/3/library/logging.config.html#configuration-file-format) to host. Default location is `/home/ubuntu/greenroad/conf.json` (can be changed in the docker-compose.yml file)
```ini
[loggers]
keys=root

[handlers]
keys=logfile

[formatters]
keys=logfileformatter

[logger_root]
level=INFO
handlers=logfile

[formatter_logfileformatter]
format=[%(asctime)s.%(msecs)03d] %(levelname)s [%(thread)d] - %(message)s

[handler_logfile]
class=handlers.RotatingFileHandler
level=INFO
args=('logfile.log','a')
formatter=logfileformatter
```
4. Start SSH agent and add key: `eval $(ssh-agent) && ssh-add <path to ssh key file>`
5. Build: `docker-compose --context greenroad build`
6. Two options for deploy: 
    - Direct deployment `docker-compose --context greenroad up --detach`
    - Portainer deployment (recommended): Follow instructions found in the *deployment-server* repository
