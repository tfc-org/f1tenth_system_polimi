from glob import glob

from setuptools import find_packages, setup

package_name = 'polimi_car'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='TF-Costantini',
    maintainer_email='tommasofabrizio.costantini@mail.polimi.it',
    description="The car's hardware as ROS topics.",
    license='MIT',
    tests_require=['pytest'],
)
