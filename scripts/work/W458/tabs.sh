#!/bin/sh
cd generated/work_W458 || exit 1
curl -sSL --max-filesize 524288 --max-time 25 -w '%{http_code} %{content_type} %{size_download}\n' 'https://docs.google.com/spreadsheets/d/195Rtc8kj4b74LtIyakqGP-iHhm36vyT5i8w7H5JjOV8/export?format=csv&gid=202652133' -o reference.txt
curl -sSL --max-filesize 524288 --max-time 25 -w '%{http_code} %{content_type} %{size_download}\n' 'https://docs.qq.com/sheet/DY1lIQUtaUmRKWkdL?tab=BB08J2' -o column.txt
