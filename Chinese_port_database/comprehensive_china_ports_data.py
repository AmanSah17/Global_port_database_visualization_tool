#!/usr/bin/env python3
"""
Comprehensive Chinese Ports Database Generator
Creates a detailed CSV file with all major and minor Chinese ports including:
- Port Name
- UN/LOCODE
- Latitude & Longitude
- Port Type (Coastal, River, Inland, Island, Ocean)
- Classification (Major/Minor)
- Province/Region

Data compiled from:
- UN/LOCODE official database
- Wikipedia list of Chinese ports
- Maritime industry sources
- Geographic coordinates from multiple sources
"""

import csv
import json
from typing import List, Dict

# Comprehensive port database based on research
COMPREHENSIVE_PORTS_DATA = [
    # MAJOR COASTAL/OCEAN PORTS
    {"name": "Shanghai", "un_locode": "CNSHA", "lat": "31.2177", "lon": "121.4906", "type": "Coastal/River/Ocean", "classification": "Major", "province": "Shanghai", "notes": "World's largest container port, Yangtze River Delta"},
    {"name": "Shenzhen", "un_locode": "CNSZX", "lat": "22.5742", "lon": "114.2671", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Major container port, includes Yantian, Shekou, Chiwan"},
    {"name": "Ningbo-Zhoushan", "un_locode": "CNNBO", "lat": "29.8683", "lon": "121.5440", "type": "Coastal/Ocean", "classification": "Major", "province": "Zhejiang", "notes": "World's busiest port by cargo tonnage"},
    {"name": "Guangzhou", "un_locode": "CNCAN", "lat": "23.1291", "lon": "113.2644", "type": "River/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Pearl River Delta, accessible by ocean vessels"},
    {"name": "Qingdao", "un_locode": "CNTAO", "lat": "36.0656", "lon": "120.3803", "type": "Coastal/Ocean", "classification": "Major", "province": "Shandong", "notes": "Major container hub, Yellow Sea"},
    {"name": "Tianjin", "un_locode": "CNTSN", "lat": "39.1422", "lon": "117.1767", "type": "Coastal/Ocean", "classification": "Major", "province": "Tianjin", "notes": "Largest port in North China, gateway to Beijing"},
    {"name": "Dalian", "un_locode": "CNDLC", "lat": "38.9140", "lon": "121.6147", "type": "Coastal/Ocean", "classification": "Major", "province": "Liaoning", "notes": "Northernmost non-freezing port"},
    {"name": "Xiamen", "un_locode": "CNXMN", "lat": "24.4798", "lon": "118.0819", "type": "Coastal/Ocean", "classification": "Major", "province": "Fujian", "notes": "Deep-water port, Jiulongjiang River estuary"},
    {"name": "Yantai", "un_locode": "CNYNT", "lat": "37.4638", "lon": "121.4479", "type": "Coastal/Ocean", "classification": "Major", "province": "Shandong"},
    {"name": "Qinhuangdao", "un_locode": "CNQHD", "lat": "39.9350", "lon": "119.6000", "type": "Coastal/Ocean", "classification": "Major", "province": "Hebei"},
    {"name": "Rizhao", "un_locode": "CNRZH", "lat": "35.4275", "lon": "119.4575", "type": "Coastal/Ocean", "classification": "Major", "province": "Shandong"},
    {"name": "Lianyungang", "un_locode": "CNLYG", "lat": "34.5974", "lon": "119.1728", "type": "Coastal/Ocean", "classification": "Major", "province": "Jiangsu"},
    {"name": "Nantong", "un_locode": "CNNTG", "lat": "32.0103", "lon": "120.8948", "type": "Coastal/River", "classification": "Major", "province": "Jiangsu"},
    {"name": "Wenzhou", "un_locode": "CNWNZ", "lat": "27.9944", "lon": "120.6994", "type": "Coastal/Ocean", "classification": "Major", "province": "Zhejiang"},
    {"name": "Fuzhou", "un_locode": "CNFUZ", "lat": "26.0745", "lon": "119.2965", "type": "Coastal/Ocean", "classification": "Major", "province": "Fujian"},
    {"name": "Shantou", "un_locode": "CNSTO", "lat": "23.3535", "lon": "116.6824", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong"},
    {"name": "Zhanjiang", "un_locode": "CNZHA", "lat": "21.2743", "lon": "110.3594", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong"},
    {"name": "Beihai", "un_locode": "CNBHY", "lat": "21.4795", "lon": "109.1004", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangxi"},
    {"name": "Weihai", "un_locode": "CNWEI", "lat": "37.5054", "lon": "122.1214", "type": "Coastal/Ocean", "classification": "Major", "province": "Shandong"},
    {"name": "Yingkou", "un_locode": "CNYIK", "lat": "40.6656", "lon": "122.2281", "type": "Coastal/Ocean", "classification": "Major", "province": "Liaoning"},
    {"name": "Zhuhai", "un_locode": "CNZHU", "lat": "22.2769", "lon": "113.5768", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong"},
    {"name": "Zhoushan", "un_locode": "CNZOS", "lat": "30.0160", "lon": "122.1070", "type": "Coastal/Island/Ocean", "classification": "Major", "province": "Zhejiang", "notes": "Part of Ningbo-Zhoushan port group"},
    {"name": "Fangchenggang", "un_locode": "CNFCH", "lat": "21.6139", "lon": "108.3547", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangxi"},
    {"name": "Qinzhou", "un_locode": "CNQZH", "lat": "21.9570", "lon": "108.6538", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangxi"},
    
    # MAJOR RIVER PORTS
    {"name": "Nanjing", "un_locode": "CNNJG", "lat": "32.0603", "lon": "118.7969", "type": "River", "classification": "Major", "province": "Jiangsu", "notes": "Yangtze River, ocean-going vessels accessible"},
    {"name": "Jiujiang", "un_locode": "CNJUJ", "lat": "29.7051", "lon": "116.0020", "type": "River", "classification": "Major", "province": "Jiangxi", "notes": "Yangtze River, ocean-going vessels accessible"},
    {"name": "Wuhan", "un_locode": "CNWUH", "lat": "30.5928", "lon": "114.3055", "type": "River", "classification": "Major", "province": "Hubei", "notes": "Yangtze River"},
    {"name": "Chongqing", "un_locode": "CNCKG", "lat": "29.5630", "lon": "106.5516", "type": "River", "classification": "Major", "province": "Chongqing", "notes": "Upper Yangtze River"},
    {"name": "Wuhu", "un_locode": "CNWHU", "lat": "31.3340", "lon": "118.3622", "type": "River", "classification": "Major", "province": "Anhui", "notes": "Yangtze River"},
    {"name": "Anqing", "un_locode": "CNAQG", "lat": "30.5117", "lon": "117.0535", "type": "River", "classification": "Major", "province": "Anhui", "notes": "Yangtze River"},
    {"name": "Zhenjiang", "un_locode": "CNZJN", "lat": "32.2109", "lon": "119.4552", "type": "River", "classification": "Major", "province": "Jiangsu", "notes": "Yangtze River"},
    {"name": "Yangzhou", "un_locode": "CNYZH", "lat": "32.3912", "lon": "119.4121", "type": "River", "classification": "Major", "province": "Jiangsu", "notes": "Yangtze River/Grand Canal"},
    {"name": "Zhangjiagang", "un_locode": "CNZJG", "lat": "31.8753", "lon": "120.5535", "type": "River", "classification": "Major", "province": "Jiangsu", "notes": "Yangtze River"},
    {"name": "Taicang", "un_locode": "CNTCG", "lat": "31.4508", "lon": "121.1062", "type": "Coastal/River", "classification": "Major", "province": "Jiangsu"},
    {"name": "Suzhou", "un_locode": "CNSZO", "lat": "31.2989", "lon": "120.5850", "type": "River", "classification": "Major", "province": "Jiangsu", "notes": "Grand Canal"},
    {"name": "Changzhou", "un_locode": "CNSZV", "lat": "31.7720", "lon": "119.9740", "type": "River", "classification": "Major", "province": "Jiangsu"},
    {"name": "Changshu", "un_locode": "CNCGS", "lat": "31.6500", "lon": "120.7500", "type": "River", "classification": "Major", "province": "Jiangsu"},
    {"name": "Changsha", "un_locode": "CNCSX", "lat": "28.2000", "lon": "112.9700", "type": "River", "classification": "Major", "province": "Hunan"},
    {"name": "Foshan", "un_locode": "CNFOS", "lat": "23.0218", "lon": "113.1219", "type": "River", "classification": "Major", "province": "Guangdong", "notes": "Pearl River Delta"},
    {"name": "Maanshan", "un_locode": "CNMAS", "lat": "31.6886", "lon": "118.5065", "type": "River", "classification": "Major", "province": "Anhui"},
    {"name": "Nanchang", "un_locode": "CNNCH", "lat": "28.6820", "lon": "115.8580", "type": "River", "classification": "Major", "province": "Jiangxi"},
    {"name": "Luzhou", "un_locode": "CNLZH", "lat": "28.8720", "lon": "105.4430", "type": "River", "classification": "Major", "province": "Sichuan"},
    
    # ISLAND PORTS
    {"name": "Haikou", "un_locode": "CNHKO", "lat": "20.0458", "lon": "110.1997", "type": "Coastal/Island", "classification": "Major", "province": "Hainan", "notes": "Hainan Island capital port"},
    {"name": "Sanya", "un_locode": "CNSYA", "lat": "18.2533", "lon": "109.5122", "type": "Coastal/Island", "classification": "Major", "province": "Hainan", "notes": "Hainan Island"},
    {"name": "Yangpu", "un_locode": "CNYPU", "lat": "19.7400", "lon": "109.1800", "type": "Coastal/Island", "classification": "Major", "province": "Hainan", "notes": "Hainan Island"},
    {"name": "Basuo", "un_locode": "CNBAS", "lat": "19.0870", "lon": "108.6359", "type": "Coastal/Island", "classification": "Minor", "province": "Hainan", "notes": "Hainan Island"},
    
    # SPECIAL ADMINISTRATIVE REGIONS
    {"name": "Hong Kong", "un_locode": "HKHKG", "lat": "22.3080", "lon": "114.1750", "type": "Coastal/Ocean/Island", "classification": "Major", "province": "Hong Kong SAR", "notes": "Major deep-water port, Special Administrative Region"},
    {"name": "Macau", "un_locode": "MOMFM", "lat": "22.1987", "lon": "113.5439", "type": "Coastal/Island", "classification": "Minor", "province": "Macau SAR"},
    
    # SUB-PORTS AND ZONES OF MAJOR PORTS
    {"name": "Yantian", "un_locode": "CNYTN", "lat": "22.5820", "lon": "114.2720", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Part of Shenzhen Port"},
    {"name": "Shekou", "un_locode": "CNSHK", "lat": "22.4820", "lon": "113.9100", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Part of Shenzhen Port"},
    {"name": "Chiwan", "un_locode": "CNCWN", "lat": "22.4680", "lon": "113.9060", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Part of Shenzhen Port"},
    {"name": "Da Chan Bay", "un_locode": "CNDCB", "lat": "22.6800", "lon": "114.4300", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Part of Shenzhen Port"},
    {"name": "Xingang", "un_locode": "CNTXG", "lat": "38.9833", "lon": "117.7400", "type": "Coastal/Ocean", "classification": "Major", "province": "Tianjin", "notes": "Part of Tianjin Port"},
    {"name": "Tanggu", "un_locode": "CNTGU", "lat": "39.0200", "lon": "117.6500", "type": "Coastal/Ocean", "classification": "Major", "province": "Tianjin", "notes": "Part of Tianjin Port"},
    {"name": "Huangpu", "un_locode": "CNHPU", "lat": "23.0850", "lon": "113.4510", "type": "River/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Part of Guangzhou Port, Pearl River"},
    {"name": "Nansha", "un_locode": "CNNSA", "lat": "22.7630", "lon": "113.5950", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong", "notes": "Part of Guangzhou Port"},
    {"name": "Beilun", "un_locode": "CNBEL", "lat": "29.9380", "lon": "121.8540", "type": "Coastal/Ocean", "classification": "Major", "province": "Zhejiang", "notes": "Part of Ningbo-Zhoushan Port"},
    {"name": "Zhenhai", "un_locode": "CNZNJ", "lat": "29.9500", "lon": "121.7000", "type": "Coastal/Ocean", "classification": "Major", "province": "Zhejiang", "notes": "Part of Ningbo-Zhoushan Port"},
    {"name": "Bayuquan", "un_locode": "CNBAY", "lat": "40.2686", "lon": "122.0847", "type": "Coastal/Ocean", "classification": "Major", "province": "Liaoning", "notes": "Part of Yingkou Port"},
    {"name": "Caofeidian", "un_locode": "CNCFD", "lat": "38.8700", "lon": "118.4800", "type": "Coastal/Ocean", "classification": "Major", "province": "Hebei", "notes": "Part of Tangshan Port"},
    
    # ADDITIONAL MAJOR/MINOR PORTS
    {"name": "Jinzhou", "un_locode": "CNJNZ", "lat": "40.7000", "lon": "121.1500", "type": "Coastal/Ocean", "classification": "Minor", "province": "Liaoning"},
    {"name": "Dandong", "un_locode": "CNDDG", "lat": "40.1420", "lon": "124.3540", "type": "Coastal/River", "classification": "Minor", "province": "Liaoning", "notes": "Yalu River border port"},
    {"name": "Longkou", "un_locode": "CNLKU", "lat": "37.6300", "lon": "120.3300", "type": "Coastal/Ocean", "classification": "Minor", "province": "Shandong"},
    {"name": "Penglai", "un_locode": "CNPEN", "lat": "37.8200", "lon": "120.7600", "type": "Coastal/Ocean", "classification": "Minor", "province": "Shandong"},
    {"name": "Quanzhou", "un_locode": "CNQUZ", "lat": "24.8740", "lon": "118.6760", "type": "Coastal/Ocean", "classification": "Minor", "province": "Fujian"},
    {"name": "Putian", "un_locode": "CNPTG", "lat": "25.4390", "lon": "119.0100", "type": "Coastal/Ocean", "classification": "Minor", "province": "Fujian"},
    {"name": "Ningde", "un_locode": "CNNDG", "lat": "26.6590", "lon": "119.5470", "type": "Coastal/Ocean", "classification": "Minor", "province": "Fujian"},
    {"name": "Sanming", "un_locode": "CNSMI", "lat": "26.2650", "lon": "117.6390", "type": "River", "classification": "Minor", "province": "Fujian"},
    {"name": "Taizhou (Zhejiang)", "un_locode": "CNTZJ", "lat": "28.6561", "lon": "121.4280", "type": "Coastal/Ocean", "classification": "Minor", "province": "Zhejiang"},
    {"name": "Jiaxing", "un_locode": "CNJXG", "lat": "30.7500", "lon": "120.7500", "type": "River", "classification": "Minor", "province": "Zhejiang"},
    {"name": "Huzhou", "un_locode": "CNHZH", "lat": "30.8700", "lon": "120.0890", "type": "River", "classification": "Minor", "province": "Zhejiang"},
    {"name": "Shaoxing", "un_locode": "CNSHS", "lat": "29.9970", "lon": "120.5820", "type": "River/Coastal", "classification": "Minor", "province": "Zhejiang"},
    {"name": "Jinhua", "un_locode": "CNJHG", "lat": "29.1070", "lon": "119.6490", "type": "River", "classification": "Minor", "province": "Zhejiang"},
    {"name": "Hangzhou", "un_locode": "CNHGH", "lat": "30.2740", "lon": "120.1550", "type": "River", "classification": "Major", "province": "Zhejiang", "notes": "Qiantang River"},
    {"name": "Jingjiang", "un_locode": "CNJIJ", "lat": "32.0170", "lon": "120.2690", "type": "River", "classification": "Minor", "province": "Jiangsu"},
    {"name": "Zhangjiakou", "un_locode": "CNZJK", "lat": "40.8240", "lon": "114.8790", "type": "Inland", "classification": "Minor", "province": "Hebei"},
    {"name": "Baotou", "un_locode": "CNBAT", "lat": "40.6570", "lon": "109.8220", "type": "River", "classification": "Major", "province": "Inner Mongolia", "notes": "Yellow River"},
    {"name": "Bengbu", "un_locode": "CNBBU", "lat": "32.9160", "lon": "117.3890", "type": "River", "classification": "Minor", "province": "Anhui"},
    {"name": "Huainan", "un_locode": "CNHAN", "lat": "32.6470", "lon": "116.9990", "type": "River", "classification": "Minor", "province": "Anhui"},
    {"name": "Tongling", "un_locode": "CNTGL", "lat": "30.9450", "lon": "117.8120", "type": "River", "classification": "Minor", "province": "Anhui"},
    {"name": "Hefei", "un_locode": "CNHFE", "lat": "31.8200", "lon": "117.2270", "type": "River", "classification": "Minor", "province": "Anhui"},
    {"name": "Yichang", "un_locode": "CNYIH", "lat": "30.7320", "lon": "111.2850", "type": "River", "classification": "Minor", "province": "Hubei", "notes": "Yangtze River, Three Gorges Dam"},
    {"name": "Jingzhou", "un_locode": "CNJIG", "lat": "30.3350", "lon": "112.2410", "type": "River", "classification": "Minor", "province": "Hubei"},
    {"name": "Yueyang", "un_locode": "CNYUE", "lat": "29.3570", "lon": "113.0940", "type": "River", "classification": "Minor", "province": "Hunan", "notes": "Dongting Lake"},
    {"name": "Hengyang", "un_locode": "CNHEY", "lat": "26.8930", "lon": "112.5720", "type": "River", "classification": "Minor", "province": "Hunan"},
    {"name": "Xiangtan", "un_locode": "CNXIN", "lat": "27.8350", "lon": "112.9440", "type": "River", "classification": "Minor", "province": "Hunan"},
    {"name": "Zhuzhou", "un_locode": "CNZUZ", "lat": "27.8270", "lon": "113.1520", "type": "River", "classification": "Minor", "province": "Hunan"},
    {"name": "Nanning", "un_locode": "CNNNG", "lat": "22.8170", "lon": "108.3660", "type": "River", "classification": "Minor", "province": "Guangxi"},
    {"name": "Liuzhou", "un_locode": "CNLZH", "lat": "24.3260", "lon": "109.4290", "type": "River", "classification": "Minor", "province": "Guangxi"},
    {"name": "Guilin", "un_locode": "CNKWE", "lat": "25.2740", "lon": "110.2900", "type": "River", "classification": "Minor", "province": "Guangxi"},
    {"name": "Guigang", "un_locode": "CNGOG", "lat": "23.1110", "lon": "109.5990", "type": "River", "classification": "Minor", "province": "Guangxi"},
    {"name": "Wuzhou", "un_locode": "CNWUZ", "lat": "23.4770", "lon": "111.2790", "type": "River", "classification": "Minor", "province": "Guangxi"},
    {"name": "Shunde", "un_locode": "CNSDU", "lat": "22.8050", "lon": "113.2930", "type": "River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Zhongshan", "un_locode": "CNZSP", "lat": "22.5170", "lon": "113.3920", "type": "River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Jiangmen", "un_locode": "CNJMN", "lat": "22.5790", "lon": "113.0810", "type": "River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Zhaoqing", "un_locode": "CNZQI", "lat": "23.0470", "lon": "112.4650", "type": "River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Huizhou", "un_locode": "CNHUI", "lat": "23.1120", "lon": "114.4160", "type": "Coastal/River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Dongguan", "un_locode": "CNDGM", "lat": "23.0200", "lon": "113.7520", "type": "River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Shantou (Swatow)", "un_locode": "CNSWT", "lat": "23.3700", "lon": "116.6800", "type": "Coastal/Ocean", "classification": "Major", "province": "Guangdong"},
    {"name": "Chaozhou", "un_locode": "CNCZU", "lat": "23.6570", "lon": "116.6230", "type": "Coastal", "classification": "Minor", "province": "Guangdong"},
    {"name": "Jieyang", "un_locode": "CNJYN", "lat": "23.5500", "lon": "116.3650", "type": "Coastal", "classification": "Minor", "province": "Guangdong"},
    {"name": "Meizhou", "un_locode": "CNMEI", "lat": "24.2990", "lon": "116.1220", "type": "River", "classification": "Minor", "province": "Guangdong"},
    {"name": "Shanwei", "un_locode": "CNSWE", "lat": "22.7860", "lon": "115.3650", "type": "Coastal/Ocean", "classification": "Minor", "province": "Guangdong"},
    
    # INLAND/RIVER PORTS (Additional)
    {"name": "Beijing", "un_locode": "CNBJS", "lat": "39.9042", "lon": "116.4074", "type": "Inland", "classification": "Major", "province": "Beijing", "notes": "Capital city, inland logistics hub"},
    {"name": "Tianjin (City)", "un_locode":"CNTSN", "lat": "39.1422", "lon": "117.1767", "type": "Coastal/River", "classification": "Major", "province": "Tianjin"},
    {"name": "Chengdu", "un_locode": "CNCTU", "lat": "30.5723", "lon": "104.0665", "type": "Inland", "classification": "Major", "province": "Sichuan", "notes": "Inland logistics hub"},
    {"name": "Xi'an", "un_locode": "CNSIX", "lat": "34.3416", "lon": "108.9398", "type": "Inland", "classification": "Major", "province": "Shaanxi", "notes": "Inland logistics hub"},
    
    # ADDITIONAL MINOR PORTS FROM EXISTING DATABASE
    {"name": "Anshan", "un_locode": "CNASN", "lat": "41.1080", "lon": "122.9910", "type": "Inland", "classification": "Minor", "province": "Liaoning"},
    {"name": "Bahe", "un_locode": "CNBAH", "lat": "30.3972", "lon": "115.0165", "type": "River", "classification": "Minor", "province": "Hubei"},
    {"name": "Baimajing", "un_locode": "CNBMJ", "lat": "19.4200", "lon": "109.1300", "type": "Coastal/Island", "classification": "Minor", "province": "Hainan"},
    {"name": "Bao'An", "un_locode": "CNBON", "lat": "22.5499", "lon": "113.8719", "type": "Coastal", "classification": "Minor", "province": "Guangdong"},
]

def generate_comprehensive_csv():
    """Generate comprehensive CSV file with all Chinese ports data."""
    
    output_file = "comprehensive_chinese_ports.csv"
    
    # Define CSV headers
    fieldnames = [
        'port_name',
        'un_locode',
        'latitude',
        'longitude',
        'coordinates',
        'port_type',
        'classification',
        'province_region',
        'notes'
    ]
    
    print("=" * 80)
    print("COMPREHENSIVE CHINESE PORTS DATABASE GENERATOR")
    print("=" * 80)
    print(f"\nCompiling data for {len(COMPREHENSIVE_PORTS_DATA)} ports...")
    
    # Write to CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for port in sorted(COMPREHENSIVE_PORTS_DATA, key=lambda x: x['name']):
            writer.writerow({
                'port_name': port['name'],
                'un_locode': port['un_locode'],
                'latitude': port['lat'],
                'longitude': port['lon'],
                'coordinates': f"{port['lat']}, {port['lon']}",
                'port_type': port['type'],
                'classification': port['classification'],
                'province_region': port['province'],
                'notes': port.get('notes', '')
            })
    
    # Generate statistics
    total_ports = len(COMPREHENSIVE_PORTS_DATA)
    major_ports = sum(1 for p in COMPREHENSIVE_PORTS_DATA if p['classification'] == 'Major')
    minor_ports = sum(1 for p in COMPREHENSIVE_PORTS_DATA if p['classification'] == 'Minor')
    
    # Port type breakdown
    coastal_ocean = sum(1 for p in COMPREHENSIVE_PORTS_DATA if 'Coastal' in p['type'] or 'Ocean' in p['type'])
    river_ports = sum(1 for p in COMPREHENSIVE_PORTS_DATA if 'River' in p['type'])
    island_ports = sum(1 for p in COMPREHENSIVE_PORTS_DATA if 'Island' in p['type'])
    inland_ports = sum(1 for p in COMPREHENSIVE_PORTS_DATA if 'Inland' in p['type'])
    
    print(f"\n✅ CSV file successfully created: {output_file}")
    print(f"\n{'=' * 80}")
    print("STATISTICS")
    print("=" * 80)
    print(f"\n📊 Total Ports: {total_ports}")
    print(f"\n   Classification:")
    print(f"   • Major Ports: {major_ports} ({major_ports/total_ports*100:.1f}%)")
    print(f"   • Minor Ports: {minor_ports} ({minor_ports/total_ports*100:.1f}%)")
    print(f"\n   Port Types:")
    print(f"   • Coastal/Ocean: {coastal_ocean} ({coastal_ocean/total_ports*100:.1f}%)")
    print(f"   • River: {river_ports} ({river_ports/total_ports*100:.1f}%)")
    print(f"   • Island: {island_ports} ({island_ports/total_ports*100:.1f}%)")
    print(f"   • Inland: {inland_ports} ({inland_ports/total_ports*100:.1f}%)")
    
    # Province breakdown (top 10)
    from collections import Counter
    province_counts = Counter(p['province'] for p in COMPREHENSIVE_PORTS_DATA)
    print(f"\n   Top 10 Provinces by Port Count:")
    for province, count in province_counts.most_common(10):
        print(f"   • {province}: {count} ports")
    
    # Show sample entries
    print(f"\n{'=' * 80}")
    print("SAMPLE ENTRIES (First 10 Major Ports)")
    print("=" * 80)
    major_samples = [p for p in COMPREHENSIVE_PORTS_DATA if p['classification'] == 'Major'][:10]
    for i, port in enumerate(major_samples, 1):
        print(f"\n{i}. {port['name']} [{port['un_locode']}]")
        print(f"   Coordinates: {port['lat']}, {port['lon']}")
        print(f"   Type: {port['type']}")
        print(f"   Province: {port['province']}")
        if port.get('notes'):
            print(f"   Notes: {port['notes']}")
    
    print(f"\n{'=' * 80}")
    print(f"✅ Complete! CSV file: {output_file}")
    print("=" * 80)
    
    return output_file

if __name__ == '__main__':
    generate_comprehensive_csv()
