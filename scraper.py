# -*- coding: utf-8 -*-
import sys
import urllib.parse
import re
import datetime
import simplejson as json

import xbmcgui
import xbmcplugin
import xbmc

from lib import Cache, create_tables


def get_params():
    param_string = sys.argv[2][1:]
    if param_string:
        return dict(urllib.parse.parse_qsl(param_string))
    return {}

def get_directory_files(path):
    res = Cache().get_or_download_list(path)
    files = json.loads(res).get("result")
    return files

def get_episode_list(path):
    files = get_directory_files(path)
    for file in files['files']:
        if file['filetype'] == 'directory':
            get_episode_list(file['file'])
        else :
            liz = xbmcgui.ListItem(file['title'], offscreen=True)
            tags = liz.getVideoInfoTag()
            tags.setTitle(file['title'])
            tags.setSeason(file['season'])
            tags.setEpisode(file['episode'])
            tags.addAvailableArtwork(file['thumbnail'], 'thumb')
            url = path + '|' + file['file']
            xbmcplugin.addDirectoryItem(handle=plugin_handle, url=url, listitem=liz, isFolder=False)

def get_episode_details(path, filepath):
    files = get_directory_files(path)

    info = {}
    for file in files['files']:
        if file['file'] == filepath:
            info = file
        
    if info:
        title = info['title']
        liz = xbmcgui.ListItem(title, offscreen=True)
        tags = liz.getVideoInfoTag()
        tags.setTitle(title)
        tags.setYear(info['year'])
        tags.setRatings(info['rating'])
        tags.setPlotOutline(info['plotoutline'])
        tags.setPlot(info['plot'])
        tags.setSeason(info['season'])
        tags.setEpisode(info['episode'])
        tags.setGenres(info['genre'])
        tags.setOriginalTitle(info['originaltitle'])
        tags.setTagLine(info['tagline'])
        tags.setMpaa(info['mpaa'])
        tags.setTrailer(info['trailer'])
        tags.setCountries(info['country'])
        tags.setIMDBNumber(info['imdbnumber'])
        tags.setProductionCode(info['productioncode'])
        tags.setShowLinks(info['showlink'])
        tags.setWriters(info['writer'])
        tags.setDirectors(info['director'])
        tags.setStudios(info['studio'])
        tags.setPremiered(info['premiered'])
        tags.setFirstAired(info['firstaired'])
        tags.setCast(info['cast'])
        tags.setTags(info['tag'])
        for key, val in info['art'].items():
            tags.addAvailableArtwork(val, key)

        xbmcplugin.setResolvedUrl(handle=plugin_handle, succeeded=True, listitem=liz)

params = get_params()
plugin_handle = int(sys.argv[1])
action = params.get('action')
#initialize DB
create_tables()
    
# cache warming
cache = Cache()
cache.delete_expired()

if action == 'find':
    title = params['title']
    year = params.get('year', 'not specified')
    xbmc.log(f'Find video with title "{title}" from year {year}', xbmc.LOGDEBUG)
    dialog = xbmcgui.Dialog()
    path = dialog.browseSingle(0, 'Select video series', 'video', '', True, True, 'addons://sources/video/')

    files = get_directory_files(path)
    file = files['files'][0]

    liz = xbmcgui.ListItem(file['showtitle'], offscreen=True)
    liz.setArt({'thumb': file['thumbnail']})
    liz.setProperty('relevance', '1.0')
    xbmcplugin.addDirectoryItem(handle=plugin_handle, url=path, listitem=liz, isFolder=True)
        
elif action == 'getdetails':
    path = params.get('url')
            
    files = get_directory_files(path)
    info = files['files'][0]

    title = info['showtitle']
    xbmc.log('Get tv show details callback', xbmc.LOGDEBUG)
    url = path;
    liz = xbmcgui.ListItem(title, offscreen=True)
    tags = liz.getVideoInfoTag()
    tags.setTitle(title)
    tags.setYear(info['year'])
    tags.setRatings(info['rating'])
    tags.setPlotOutline(info['plotoutline'])
    tags.setPlot(info['plot'])
    tags.setGenres(info['genre'])
    tags.setEpisodeGuide(url)
    tags.setOriginalTitle(info['originaltitle'])
    tags.setTagLine(info['tagline'])
    tags.setMpaa(info['mpaa'])
    tags.setTrailer(info['trailer'])
    tags.setCountries(info['country'])
    tags.setIMDBNumber(info['imdbnumber'])
    tags.setProductionCode(info['productioncode'])
    tags.setShowLinks(info['showlink'])
    tags.setWriters(info['writer'])
    tags.setDirectors(info['director'])
    #tags.setStudios(info['studio'])
    tags.setPremiered(info['premiered'])
    tags.setFirstAired(info['firstaired'])
    tags.setCast(info['cast'])
    tags.setTags(info['tag'])
    for key, val in info['art'].items():
        tags.addAvailableArtwork(val, key)
        
    liz.setAvailableFanart([{'image': info['art']['thumb']}])
    xbmcplugin.setResolvedUrl(handle=plugin_handle, succeeded=True, listitem=liz)

elif action == 'getepisodelist':
    path = params.get('url')
    get_episode_list(path)

elif action == 'getepisodedetails':
    path, file = params['url'].split('|')
    get_episode_details(path, file)

elif action is not None:
    xbmc.log(f'Action "{action}" not implemented', xbmc.LOGDEBUG)

xbmcplugin.endOfDirectory(plugin_handle)
