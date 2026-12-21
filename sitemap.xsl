<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:s="http://www.sitemaps.org/schemas/sitemap/0.9">
<xsl:output method="html" encoding="UTF-8" indent="yes"/>
<xsl:template match="/">
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><meta name="robots" content="noindex"/>
<title>Sitemap · Jingshi Energy</title>
<style>body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif;max-width:960px;margin:40px auto;padding:0 20px;color:#1a2433;line-height:1.6}h1{font-size:24px;margin:0 0 4px}p{color:#5b6675;margin:0 0 24px}ol{padding-left:24px}li{margin:4px 0;word-break:break-all}a{color:#1559b7;text-decoration:none}a:hover{text-decoration:underline}</style></head>
<body><h1>Sitemap · Jingshi Energy</h1><p><xsl:value-of select="count(s:urlset/s:url)"/> pages</p>
<ol><xsl:for-each select="s:urlset/s:url"><li><a href="{s:loc}"><xsl:value-of select="s:loc"/></a></li></xsl:for-each></ol>
</body></html>
</xsl:template>
</xsl:stylesheet>
