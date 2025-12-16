@echo off
echo Ball Tracking System
echo ===================
echo Processing all videos in input_videos directory...

python run_system.py --mode process

echo.
echo Visualization of trajectories...
python run_system.py --mode visualize

echo.
echo System execution completed.
pause